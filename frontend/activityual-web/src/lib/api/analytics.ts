import type { Analytics } from '#lib/types.js';
import { apiRequest } from './client';
import { API_URLS } from './config';

export const listAnalytics = () =>
	apiRequest<Analytics[]>(API_URLS.analytics, '/api/analytics');
