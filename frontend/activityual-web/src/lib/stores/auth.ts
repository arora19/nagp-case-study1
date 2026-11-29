import { browser } from '$app/env';
import { derived, get, writable } from 'svelte/store';

interface AuthState {
	token: string | null;
	expiresAt: string | null;
}
const STORAGE_KEY = 'activityual-auth';

function storedState(): AuthState {
	if (!browser) return { token: null, expiresAt: null };
	try {
		const raw = localStorage.getItem(STORAGE_KEY);
		if (!raw) return { token: null, expiresAt: null };
		const state = JSON.parse(raw) as AuthState;
		if (state.expiresAt && Date.parse(state.expiresAt) <= Date.now()) {
			localStorage.removeItem(STORAGE_KEY);
			return { token: null, expiresAt: null };
		}
		return state;
	} catch {
		localStorage.removeItem(STORAGE_KEY);
		return { token: null, expiresAt: null };
	}
}
export const authState = writable<AuthState>(storedState());
export const isAuthenticated = derived(authState, ({ token }) => Boolean(token));

if (browser) {
	authState.subscribe((state) => {
		if (state.token) localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
		else localStorage.removeItem(STORAGE_KEY);
	});
}

export function loginSession(token: string, expiresAt: string): void {
	authState.set({ token, expiresAt });
}

export function logoutSession(): void {
	authState.set({ token: null, expiresAt: null });
}

export function authToken(): string | null {
	return get(authState).token;
}
