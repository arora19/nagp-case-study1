<script lang="ts">
	import { onMount } from 'svelte';
	import { listActivities } from '#lib/api/activities.js';
	import { acceptRecommendation, listRecommendations } from '#lib/api/recommendations.js';
	import type { Activity, Recommendation } from '#lib/types.js';
	import { replaceAccepted } from '#lib/utils/recommendations.js';
	import { formatTime, formatTimesInText } from '#lib/utils/display.js';

	let activities = $state<Activity[]>([]);
	let recommendations = $state<Recommendation[]>([]);
	let loading = $state(true);
	let acceptingId = $state('');
	let error = $state('');
	let feedback = $state('');

	function activityName(id: string) { return activities.find((activity) => activity.id === id)?.name || 'Activity'; }

	async function load() {
		loading = true; error = '';
		try { [activities, recommendations] = await Promise.all([listActivities(), listRecommendations()]); }
		catch (caught) { error = caught instanceof Error ? caught.message : 'Could not load recommendations. Please try again.'; }
		finally { loading = false; }
	}

	async function accept(item: Recommendation) {
		acceptingId = item.id; error = ''; feedback = '';
		try {
			const accepted = await acceptRecommendation(item.id);
			recommendations = replaceAccepted(recommendations, accepted);
			activities = await listActivities();
			feedback = accepted.type === 'Timing'
				? `${activityName(item.activityId)} now uses ${formatTime(accepted.recommendedTime)} as its preferred time.`
				: `${activityName(item.activityId)} now uses a ${accepted.recommendedFrequency} schedule.`;
		} catch (caught) { error = caught instanceof Error ? caught.message : 'Could not accept the recommendation.'; }
		finally { acceptingId = ''; }
	}

	onMount(load);
</script>

<svelte:head><title>Recommendations · Activityual</title></svelte:head>
<main class="page shell">
	<div class="page-header"><div><h1>Recommendations</h1><p class="lead">Recommendations based on your activity history.</p></div></div>
	{#if error}<p class="status-message error" role="alert">{error}</p>{/if}
	{#if feedback}<p class="status-message success">{feedback}</p>{/if}
	{#if loading}<p class="panel muted">Loading recommendations…</p>
	{:else if recommendations.length === 0}<div class="empty"><h2>No recommendation yet</h2><p>Recommendations appear after at least three completed records for an activity.</p><a class="button" href="/dashboard">Track an activity</a></div>
	{:else}<div class="grid cards">{#each recommendations as item (item.id)}<article class="panel"><div class="recommendation-top"><h2>{activityName(item.activityId)}</h2><span class:accepted={item.accepted} class="status-pill">{item.accepted ? 'Accepted' : 'Pending'}</span></div><p class="lead">{formatTimesInText(item.message)}</p><div class="metric"><span>{item.type === 'Timing' ? 'Recommended time' : 'Recommended frequency'}</span><strong>{item.type === 'Timing' ? formatTime(item.recommendedTime) : item.recommendedFrequency}</strong></div><div class="actions section">{#if item.accepted}<a class="button secondary" href="/activities">View updated activity</a>{:else}<button class="button" disabled={acceptingId === item.id} onclick={() => accept(item)}>{acceptingId === item.id ? 'Accepting…' : 'Accept recommendation'}</button>{/if}</div></article>{/each}</div>{/if}
</main>

<style>
	.recommendation-top { align-items: start; display: flex; justify-content: space-between; gap: 1rem; }
	.status-pill { background: #fff4df; border-radius: 999px; color: #8a4d0f; font-size: 0.8rem; font-weight: 800; padding: 0.45rem 0.7rem; }
	.status-pill.accepted { background: #e7f6ef; color: #176048; }
</style>
