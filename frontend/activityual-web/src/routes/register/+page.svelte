<script lang="ts">
	import { goto } from '$app/navigation';
	import { registerUser } from '#lib/api/auth.js';

	let name = $state('');
	let email = $state('');
	let password = $state('');
	let loading = $state(false);
	let error = $state('');
	let success = $state(false);

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		loading = true;
		error = '';
		try {
			await registerUser({ name, email, password });
			success = true;
			setTimeout(() => void goto('/login?registered=1'), 500);
		} catch (caught) {
			error = caught instanceof Error ? caught.message : 'Registration failed.';
		} finally {
			loading = false;
		}
	}
</script>

<svelte:head><title>Register · Activityual</title></svelte:head>

<main class="auth-wrap shell">
	<section class="panel auth-card">
		<h1>Create account</h1>
		{#if error}<p class="status-message error" role="alert">{error}</p>{/if}
		{#if success}<p class="status-message success">Account created. Opening login…</p>{/if}
		<form class="grid" onsubmit={submit}>
			<div class="field"><label for="name">Name</label><input id="name" bind:value={name} required maxlength="200" autocomplete="name" /></div>
			<div class="field"><label for="email">Email</label><input id="email" bind:value={email} required type="email" autocomplete="email" /></div>
			<div class="field"><label for="password">Password</label><input id="password" bind:value={password} required minlength="8" type="password" autocomplete="new-password" /></div>
			<button class="button" disabled={loading || success} type="submit">{loading ? 'Creating account…' : 'Create account'}</button>
		</form>
		<p class="muted section">Already registered? <a href="/login">Log in</a></p>
	</section>
</main>
