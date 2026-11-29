<script lang="ts">
	import { onMount } from 'svelte';
	import { listActivities } from '#lib/api/activities.js';
	import { listAnalytics } from '#lib/api/analytics.js';
	import { localDate, markActivity, trackingForDate } from '#lib/api/tracking.js';
	import type { Activity, ActivityLog, Analytics, TrackingStatus } from '#lib/types.js';
	import { isTrackableOnDate, streakUnit } from '#lib/utils/display.js';

	let activities = $state<Activity[]>([]);
	let analytics = $state<Analytics[]>([]);
	let logs = $state<ActivityLog[]>([]);
	let loading = $state(true);
	let actionId = $state('');
	let error = $state('');
	let feedback = $state('');
	const today = localDate();
	let selectedDate = $state(today);
	const eligibleActivities = $derived(activities.filter((activity) => isTrackableOnDate(activity, selectedDate)));

	const averageRate = $derived(
		analytics.length
			? Math.round(analytics.reduce((sum, item) => sum + item.completionRate, 0) / analytics.length)
			: 0
	);
	const totalMissed = $derived(analytics.reduce((sum, item) => sum + item.missedCount, 0));

	function analyticsFor(id: string) { return analytics.find((item) => item.activityId === id); }
	function statusFor(id: string) { return logs.find((item) => item.activityId === id)?.status || 'Not marked'; }

	async function load() {
		loading = true;
		error = '';
		try {
			[activities, logs, analytics] = await Promise.all([
				listActivities(),
				trackingForDate(selectedDate),
				listAnalytics()
			]);
		} catch (caught) {
			error = caught instanceof Error ? caught.message : 'Could not load the dashboard.';
		} finally {
			loading = false;
		}
	}

	async function mark(activity: Activity, status: TrackingStatus) {
		actionId = activity.id;
		error = '';
		feedback = '';
		try {
			if (selectedDate > today) throw new Error('Future activity dates are not allowed.');
			await markActivity(activity.id, selectedDate, status);
			feedback = `${activity.name} marked ${status}.`;
			await load();
		} catch (caught) {
			error = caught instanceof Error ? caught.message : 'Could not update the activity.';
		} finally {
			actionId = '';
		}
	}

	async function selectDate() {
		feedback = '';
		if (selectedDate > today) selectedDate = today;
		await load();
	}

	onMount(load);
</script>

<svelte:head><title>Dashboard · Activityual</title></svelte:head>

<main class="page shell">
	<div class="page-header">
		<div><h1>Dashboard</h1><p class="lead">Track your activities and view your progress.</p></div>
		<div class="dashboard-tools">
			<div class="field date-filter">
				<label for="tracking-date">Tracking date</label>
				<input id="tracking-date" type="date" max={today} bind:value={selectedDate} onchange={selectDate} />
			</div>
			<a class="button" href="/activities">Manage activities</a>
		</div>
	</div>
	{#if error}<p class="status-message error" role="alert">{error}</p>{/if}
	{#if feedback}<p class="status-message success" aria-live="polite">{feedback}</p>{/if}
	{#if loading}
		<p class="panel muted">Loading your dashboard…</p>
	{:else}
		<section class="summary-grid" aria-label="Activity summary">
			<div class="metric"><span>Activities</span><strong>{eligibleActivities.length}</strong></div>
			<div class="metric"><span>Average completion rate</span><strong>{averageRate}%</strong></div>
			<div class="metric"><span>Missed occurrences</span><strong>{totalMissed}</strong></div>
		</section>
		<section class="section">
			<h2>{selectedDate === today ? "Today's activities" : `Activities for ${selectedDate}`}</h2>
			{#if activities.length === 0}
				<div class="empty"><h3>No activities yet</h3><p>You haven't created any activities yet.</p><a class="button" href="/activities">Create your first activity</a></div>
			{:else if eligibleActivities.length === 0}
				<div class="empty"><h3>No activities scheduled</h3><p>No activities are eligible for tracking on this date.</p></div>
			{:else}
				<div class="grid cards">
					{#each eligibleActivities as activity (activity.id)}
						<activity-card name={activity.name} category={activity.category} frequency={activity.frequency} preferred-time={activity.preferredTime || ''} status={statusFor(activity.id)}>
							<div class="actions" slot="actions">
								<button class="button small" disabled={actionId === activity.id} onclick={() => mark(activity, 'Done')}>Done</button>
								<button class="button secondary small" disabled={actionId === activity.id} onclick={() => mark(activity, 'Missed')}>Missed</button>
								{#if analyticsFor(activity.id)}<streak-badge count={analyticsFor(activity.id)?.currentStreak || 0} unit={streakUnit(activity.frequency)}></streak-badge>{/if}
							</div>
						</activity-card>
					{/each}
				</div>
			{/if}
		</section>
	{/if}
</main>

<style>
	.dashboard-tools { align-items: end; display: flex; flex-wrap: wrap; gap: 0.75rem; }
	.date-filter { min-width: 180px; }
</style>
