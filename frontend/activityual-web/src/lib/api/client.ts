import { browser } from '$app/env';
import { goto } from '$app/navigation';
import { authToken, logoutSession } from '#lib/stores/auth.js';

export class ApiError extends Error {
	constructor(
		message: string,
		public status: number
	) {
		super(message);
	}
}
function errorMessage(payload: unknown): string {
	if (payload && typeof payload === 'object' && 'detail' in payload) {
		const detail = (payload as { detail: unknown }).detail;
		if (typeof detail === 'string') return detail;
		if (Array.isArray(detail)) {
			return detail.map((item) => (item as { msg?: string }).msg || 'Invalid value').join(', ');
		}
	}
	return 'The request could not be completed.';
}
export async function apiRequest<T>(
	baseUrl: string,
	path: string,
	options: RequestInit = {},
	protectedRequest = true
): Promise<T> {
	const headers = new Headers(options.headers);
	if (options.body) headers.set('Content-Type', 'application/json');
	if (protectedRequest) {
		const token = authToken();
		if (!token) throw new ApiError('Please log in to continue.', 401);
		headers.set('Authorization', `Bearer ${token}`);
	}
	const response = await fetch(`${baseUrl}${path}`, { ...options, headers });
	const payload = response.status === 204 ? null : await response.json().catch(() => null);
	if (!response.ok) {
		if (protectedRequest && response.status === 401) {
			logoutSession();
			if (browser) await goto('/login');
		}
		throw new ApiError(errorMessage(payload), response.status);
	}
	return payload as T;
}
