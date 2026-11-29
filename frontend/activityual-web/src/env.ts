import { defineEnvVars } from '@sveltejs/kit/env';

const optionalUrl = (fallback: string) => (value: string | undefined) => value || fallback;

export const variables = defineEnvVars({
	PUBLIC_AUTH_API_URL: { public: true, schema: optionalUrl('http://localhost:5001') },
	PUBLIC_ACTIVITY_API_URL: { public: true, schema: optionalUrl('http://localhost:5002') },
	PUBLIC_TRACKING_API_URL: { public: true, schema: optionalUrl('http://localhost:5003') },
	PUBLIC_ANALYTICS_API_URL: { public: true, schema: optionalUrl('http://localhost:5004') },
	PUBLIC_RECOMMENDATION_API_URL: {
		public: true,
		schema: optionalUrl('http://localhost:5005')
	}
});
