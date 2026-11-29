<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';
	import { isAuthenticated } from '#lib/stores/auth.js';

	onMount(() => void goto($isAuthenticated ? '/dashboard' : '/login'));
</script>

<main class="auth-wrap shell"><p class="muted">Opening Activityual…</p></main>
