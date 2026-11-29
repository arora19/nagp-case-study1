import type { ActivityLog, TrackingStatus } from '#lib/types.js';
import { apiRequest } from './client';
import { API_URLS } from './config';

export function localDate(date = new Date()): string {
	const offset = date.getTimezoneOffset() * 60_000;
	return new Date(date.getTime() - offset).toISOString().slice(0, 10);
}
export function trackingForDate(date: string) {
	const params = new URLSearchParams({ from: date, to: date });
	return apiRequest<ActivityLog[]>(API_URLS.tracking, `/api/tracking?${params}`);
}
export function markActivity(activityId: string, date: string, status: TrackingStatus) {
	return apiRequest<ActivityLog>(
		API_URLS.tracking,
		`/api/tracking/${activityId}/${date}/${status.toLowerCase()}`,
		{ method: 'PUT' }
	);
}
