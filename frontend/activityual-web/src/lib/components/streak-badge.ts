import { css, html, LitElement } from 'lit';

export class StreakBadge extends LitElement {
	static properties = { count: { type: Number }, unit: { type: String } };
	declare count: number;
	declare unit: 'day' | 'week';

	constructor() {
		super();
		this.count = 0;
		this.unit = 'day';
	}

	static styles = css`
		:host { display: inline-flex; }
		span { background: #fff4df; border: 1px solid #f3d497; border-radius: 999px; color: #8a4d0f; font: 700 0.85rem/1 system-ui, sans-serif; padding: 0.5rem 0.72rem; }
	`;

	render() {
		const label = `${this.count}-${this.unit} streak`;
		return html`<span aria-label=${label}>${label}</span>`;
	}
}
if (typeof customElements !== 'undefined' && !customElements.get('streak-badge')) {
	customElements.define('streak-badge', StreakBadge);
}
declare global {
	interface HTMLElementTagNameMap {
		'streak-badge': StreakBadge;
	}
}
