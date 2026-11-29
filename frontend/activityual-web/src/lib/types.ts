export type Frequency = 'Daily' | 'Weekdays' | 'Weekly';
export type TrackingStatus = 'Done' | 'Missed';

export interface User {
	id: string;
	name: string;
	email: string;
	created_at: string;
}
export interface LoginResponse {
	token: string;
	expiresAt: string;
}
export interface ActivityInput {
	name: string;
	category: string;
	frequency: Frequency;
	preferredTime: string | null;
	notes: string | null;
}

export interface Activity extends ActivityInput {
	id: string;
	userId: string;
	createdAt: string;
	updatedAt: string;
}

export interface ActivityLog {
	id: string;
	activityId: string;
	userId: string;
	activityDate: string;
	status: TrackingStatus;
	completedAt: string | null;
	createdAt: string;
	updatedAt: string;
}

export interface Analytics {
	activityId: string;
	currentStreak: number;
	completionRate: number;
	missedCount: number;
	updatedAt: string;
}

export interface Recommendation {
	id: string;
	activityId: string;
	type: 'Timing' | 'Frequency';
	message: string;
	recommendedTime: string | null;
	recommendedFrequency: Frequency | null;
	accepted: boolean;
}
