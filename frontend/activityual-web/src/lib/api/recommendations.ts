import type { Recommendation } from '#lib/types.js';
import { apiRequest } from './client';
import { API_URLS } from './config';

export const listRecommendations = () =>
	apiRequest<Recommendation[]>(API_URLS.recommendations, '/api/recommendations');

export const acceptRecommendation = (id: string) =>
	apiRequest<Recommendation>(
		API_URLS.recommendations,
		`/api/recommendations/${id}/accept`,
		{ method: 'POST' }
	);
