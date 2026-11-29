declare global {
	namespace svelteHTML {
		interface IntrinsicElements {
			'activity-card': {
				name?: string;
				category?: string;
				frequency?: string;
				'preferred-time'?: string;
				status?: string;
			};
			'streak-badge': { count?: number | string; unit?: 'day' | 'week' };
		}
	}
}

export {};
