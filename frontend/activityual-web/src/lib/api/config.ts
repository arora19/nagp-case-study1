import {
	PUBLIC_ACTIVITY_API_URL,
	PUBLIC_ANALYTICS_API_URL,
	PUBLIC_AUTH_API_URL,
	PUBLIC_RECOMMENDATION_API_URL,
	PUBLIC_TRACKING_API_URL
} from '$app/env/public';

export const apiBaseUrl = (url: string) => (url === 'same-origin' ? '' : url);

export const API_URLS = {
	auth: apiBaseUrl(PUBLIC_AUTH_API_URL),
	activities: apiBaseUrl(PUBLIC_ACTIVITY_API_URL),
	tracking: apiBaseUrl(PUBLIC_TRACKING_API_URL),
	analytics: apiBaseUrl(PUBLIC_ANALYTICS_API_URL),
	recommendations: apiBaseUrl(PUBLIC_RECOMMENDATION_API_URL)
};
