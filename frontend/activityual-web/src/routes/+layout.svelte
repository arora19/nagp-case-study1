<script lang="ts">
	import { browser } from '$app/env';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { onMount } from 'svelte';
	import { isAuthenticated, logoutSession } from '#lib/stores/auth.js';
	import '../app.css';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();
	const publicRoutes = new Set(['/', '/login', '/register']);

	$effect(() => {
		if (browser && !publicRoutes.has(page.url.pathname) && !$isAuthenticated) {
			void goto('/login');
		}
	});

	onMount(async () => {
		await Promise.all([
			import('#lib/components/activity-card.js'),
			import('#lib/components/streak-badge.js')
		]);
	});

	function logout() {
		logoutSession();
		void goto('/login');
	}
</script>

<svelte:head>
	<title>Activityual</title>
	<meta name="description" content="Build habits with clear tracking, analytics, and personalized recommendations." />
</svelte:head>

<header class="site-header">
	<div class="shell header-inner">
		<a class="brand" href={$isAuthenticated ? '/dashboard' : '/login'}>
			<span class="brand-mark">A</span>
			<span>Activityual</span>
		</a>
		{#if $isAuthenticated}
			<nav aria-label="Primary navigation">
				<a class:active={page.url.pathname === '/dashboard'} href="/dashboard">Dashboard</a>
				<a class:active={page.url.pathname === '/activities'} href="/activities">Activities</a>
				<a class:active={page.url.pathname === '/analytics'} href="/analytics">Analytics</a>
				<a class:active={page.url.pathname === '/recommendations'} href="/recommendations">Recommendations</a>
				<button type="button" onclick={logout}>Logout</button>
			</nav>
		{/if}
	</div>
</header>

{@render children()}

<style>
	.site-header { background: rgba(255,255,255,0.94); border-bottom: 1px solid #dce7e3; position: sticky; top: 0; z-index: 10; }
	.header-inner { align-items: center; display: flex; justify-content: space-between; min-height: 72px; }
	.brand { align-items: center; color: #123d32; display: inline-flex; font-size: 1.05rem; font-weight: 850; gap: 0.6rem; text-decoration: none; }
	.brand-mark { align-items: center; background: #176b54; border-radius: 10px; color: #fff; display: inline-flex; height: 34px; justify-content: center; width: 34px; }
	nav { align-items: center; display: flex; gap: 0.25rem; }
	nav a, nav button { background: none; border: 0; border-radius: 8px; color: #536a64; cursor: pointer; font-size: 0.9rem; font-weight: 700; padding: 0.6rem 0.72rem; text-decoration: none; }
	nav a:hover, nav a.active, nav button:hover { background: #edf5f2; color: #176b54; }
	@media (max-width: 760px) {
		.header-inner { align-items: flex-start; flex-direction: column; gap: 0.6rem; padding: 0.75rem 0; }
		nav { flex-wrap: wrap; }
		nav a, nav button { font-size: 0.82rem; padding: 0.45rem 0.52rem; }
	}
</style>
