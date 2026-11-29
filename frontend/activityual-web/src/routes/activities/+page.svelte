<script lang="ts">
	import { onMount } from 'svelte';
	import { createActivity, deleteActivity, listActivities, updateActivity } from '#lib/api/activities.js';
	import type { Activity, ActivityInput } from '#lib/types.js';

	const blank = (): ActivityInput => ({ name: '', category: '', frequency: 'Daily', preferredTime: null, notes: null });
	let activities = $state<Activity[]>([]);
	let form = $state<ActivityInput>(blank());
	let editingId = $state<string | null>(null);
	let loading = $state(true);
	let saving = $state(false);
	let error = $state('');
	let feedback = $state('');

	async function load() {
		loading = true;
		error = '';
		try { activities = await listActivities(); }
		catch (caught) { error = caught instanceof Error ? caught.message : 'Could not load activities.'; }
		finally { loading = false; }
	}

	function edit(activity: Activity) {
		editingId = activity.id;
		form = { name: activity.name, category: activity.category, frequency: activity.frequency, preferredTime: activity.preferredTime?.slice(0, 5) || null, notes: activity.notes };
		window.scrollTo({ top: 0, behavior: 'smooth' });
	}

	function reset() { editingId = null; form = blank(); }

	async function save(event: SubmitEvent) {
		event.preventDefault(); saving = true; error = ''; feedback = '';
		try {
			const payload = { ...form, preferredTime: form.preferredTime || null, notes: form.notes || null };
			if (editingId) { await updateActivity(editingId, payload); feedback = 'Activity updated.'; }
			else { await createActivity(payload); feedback = 'Activity created.'; }
			reset(); await load();
		} catch (caught) { error = caught instanceof Error ? caught.message : 'Could not save the activity.'; }
		finally { saving = false; }
	}

	async function remove(activity: Activity) {
		if (!confirm(`Delete ${activity.name}? This cannot be undone.`)) return;
		error = ''; feedback = '';
		try { await deleteActivity(activity.id); feedback = 'Activity deleted.'; if (editingId === activity.id) reset(); await load(); }
		catch (caught) { error = caught instanceof Error ? caught.message : 'Could not delete the activity.'; }
	}

	onMount(load);
</script>

<svelte:head><title>Activities · Activityual</title></svelte:head>
<main class="page shell">
	<div class="page-header"><div><h1>Activities</h1><p class="lead">Create and manage your activities.</p></div></div>
	{#if error}<p class="status-message error" role="alert">{error}</p>{/if}
	{#if feedback}<p class="status-message success">{feedback}</p>{/if}
	<div class="split">
		<section class="panel">
			<h2>{editingId ? 'Edit activity' : 'Create activity'}</h2>
			<form class="form-grid" onsubmit={save}>
				<div class="field"><label for="activity-name">Name</label><input id="activity-name" bind:value={form.name} required /></div>
				<div class="field"><label for="category">Category</label><input id="category" bind:value={form.category} required /></div>
				<div class="field"><label for="frequency">Frequency</label><select id="frequency" bind:value={form.frequency}>{#each ['Daily', 'Weekdays', 'Weekly'] as frequency}<option value={frequency}>{frequency}</option>{/each}</select></div>
				<div class="field"><label for="preferred-time">Preferred time</label><input id="preferred-time" bind:value={form.preferredTime} type="time" /></div>
				<div class="field full"><label for="notes">Notes</label><textarea id="notes" bind:value={form.notes} placeholder="Optional notes"></textarea></div>
				<div class="actions full"><button class="button" disabled={saving} type="submit">{saving ? 'Saving…' : editingId ? 'Save changes' : 'Create activity'}</button>{#if editingId}<button class="button secondary" type="button" onclick={reset}>Cancel</button>{/if}</div>
			</form>
		</section>
		<section>
			<h2>Your activities</h2>
			{#if loading}<p class="panel muted">Loading activities…</p>
			{:else if activities.length === 0}<div class="empty"><p>You haven't created any activities yet.</p></div>
			{:else}<div class="grid">{#each activities as activity (activity.id)}<activity-card name={activity.name} category={activity.category} frequency={activity.frequency} preferred-time={activity.preferredTime || ''}><div class="actions" slot="actions"><button class="button secondary small" onclick={() => edit(activity)}>Edit</button><button class="button danger small" onclick={() => remove(activity)}>Delete</button></div></activity-card>{/each}</div>{/if}
		</section>
	</div>
</main>
