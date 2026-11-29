import type { Activity, ActivityInput } from '#lib/types.js';
import { apiRequest } from './client';
import { API_URLS } from './config';

export const listActivities = () =>
	apiRequest<Activity[]>(API_URLS.activities, '/api/activities');

export const createActivity = (payload: ActivityInput) =>
	apiRequest<Activity>(API_URLS.activities, '/api/activities', {
		method: 'POST',
		body: JSON.stringify(payload)
	});

export const updateActivity = (id: string, payload: ActivityInput) =>
	apiRequest<Activity>(API_URLS.activities, `/api/activities/${id}`, {
		method: 'PUT',
		body: JSON.stringify(payload)
	});

export const deleteActivity = (id: string) =>
	apiRequest<null>(API_URLS.activities, `/api/activities/${id}`, { method: 'DELETE' });
