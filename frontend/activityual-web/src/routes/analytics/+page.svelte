<script lang="ts">
	import { onMount } from 'svelte';
	import { listActivities } from '#lib/api/activities.js';
	import { listAnalytics } from '#lib/api/analytics.js';
	import type { Activity, Analytics } from '#lib/types.js';
	import { streakUnit, streakValue } from '#lib/utils/display.js';

	let activities = $state<Activity[]>([]);
	let analytics = $state<Analytics[]>([]);
	let loading = $state(true);
	let error = $state('');

	function activityName(id: string) { return activities.find((activity) => activity.id === id)?.name || 'Activity'; }
	function activityFor(id: string) { return activities.find((activity) => activity.id === id); }

	async function load() {
		loading = true; error = '';
		try { [activities, analytics] = await Promise.all([listActivities(), listAnalytics()]); }
		catch (caught) { error = caught instanceof Error ? caught.message : 'Could not load analytics. Please try again.'; }
		finally { loading = false; }
	}

	onMount(load);
</script>

<svelte:head><title>Analytics · Activityual</title></svelte:head>
<main class="page shell">
	<div class="page-header"><div><h1>Analytics</h1><p class="lead">View your activity progress.</p></div></div>
	{#if error}<p class="status-message error" role="alert">{error}</p>{/if}
	{#if loading}<p class="panel muted">Loading analytics…</p>
	{:else if analytics.length === 0}<div class="empty"><h2>No analytics yet</h2><p>Complete or miss some activities to generate analytics.</p><a class="button" href="/dashboard">Open dashboard</a></div>
	{:else}<div class="grid cards">{#each analytics as item (item.activityId)}{@const activity = activityFor(item.activityId)}<article class="panel"><div class="page-header compact"><h2>{activityName(item.activityId)}</h2>{#if activity}<streak-badge count={item.currentStreak} unit={streakUnit(activity.frequency)}></streak-badge>{/if}</div><div class="summary-grid"><div class="metric"><span>Current streak</span><strong>{activity ? streakValue(item.currentStreak, activity.frequency) : item.currentStreak}</strong></div><div class="metric"><span>Completion rate</span><strong>{item.completionRate}%</strong></div><div class="metric"><span>Missed occurrences</span><strong>{item.missedCount}</strong></div></div></article>{/each}</div>{/if}
</main>

<style>.compact { align-items: center; margin-bottom: 1rem; }</style>
