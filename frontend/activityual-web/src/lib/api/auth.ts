import type { LoginResponse, User } from '#lib/types.js';
import { API_URLS } from './config';
import { apiRequest } from './client';

export function registerUser(payload: { name: string; email: string; password: string }) {
	return apiRequest<User>(API_URLS.auth, '/api/auth/register', {
		method: 'POST',
		body: JSON.stringify(payload)
	}, false);
}
export function loginUser(payload: { email: string; password: string }) {
	return apiRequest<LoginResponse>(API_URLS.auth, '/api/auth/login', {
		method: 'POST',
		body: JSON.stringify(payload)
	}, false);
}
