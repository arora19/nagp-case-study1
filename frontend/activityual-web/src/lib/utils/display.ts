import type { Activity, Frequency } from '#lib/types.js';

export function formatTime(value: string | null | undefined): string {
	if (!value) return 'Not set';
	const match = /^(\d{1,2}):(\d{2})(?::\d{2})?$/.exec(value);
	if (!match) return value;
	const hour = Number(match[1]);
	const displayHour = hour % 12 || 12;
	return `${displayHour}:${match[2]} ${hour < 12 ? 'AM' : 'PM'}`;
}

export function formatTimesInText(value: string): string {
	return value.replace(/\b([01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?\b/g, (time) => formatTime(time));
}

export function streakUnit(frequency: Frequency): 'day' | 'week' {
	return frequency === 'Weekly' ? 'week' : 'day';
}

export function streakValue(count: number, frequency: Frequency): string {
	const unit = streakUnit(frequency);
	return `${count} ${unit}${count === 1 ? '' : 's'}`;
}

export function isTrackableOnDate(activity: Activity, value: string): boolean {
	if (activity.frequency !== 'Weekdays') return true;
	const [year, month, day] = value.split('-').map(Number);
	const weekday = new Date(year, month - 1, day).getDay();
	return weekday >= 1 && weekday <= 5;
}
