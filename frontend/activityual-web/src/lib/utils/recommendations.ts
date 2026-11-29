import type { Recommendation } from '#lib/types.js';

export function replaceAccepted(
	recommendations: Recommendation[],
	accepted: Recommendation
): Recommendation[] {
	return recommendations.map((item) => (item.id === accepted.id ? accepted : item));
}
