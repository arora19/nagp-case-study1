<script lang="ts">
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { loginUser } from '#lib/api/auth.js';
	import { loginSession } from '#lib/stores/auth.js';

	let email = $state('');
	let password = $state('');
	let loading = $state(false);
	let error = $state('');

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		loading = true;
		error = '';
		try {
			const response = await loginUser({ email, password });
			loginSession(response.token, response.expiresAt);
			await goto('/dashboard');
		} catch (caught) {
			error = caught instanceof Error ? caught.message : 'Login failed.';
		} finally {
			loading = false;
		}
	}
</script>

<svelte:head><title>Login · Activityual</title></svelte:head>

<main class="auth-wrap shell">
	<section class="panel auth-card">
		<h1>Log in</h1>
		{#if page.url.searchParams.get('registered')}<p class="status-message success">Account created. Log in to continue.</p>{/if}
		{#if error}<p class="status-message error" role="alert">{error}</p>{/if}
		<form class="grid" onsubmit={submit}>
			<div class="field"><label for="email">Email</label><input id="email" bind:value={email} required type="email" autocomplete="email" /></div>
			<div class="field"><label for="password">Password</label><input id="password" bind:value={password} required type="password" autocomplete="current-password" /></div>
			<button class="button" disabled={loading} type="submit">{loading ? 'Logging in…' : 'Log in'}</button>
		</form>
		<p class="muted section">New to Activityual? <a href="/register">Create an account</a></p>
	</section>
</main>
