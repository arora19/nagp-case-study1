import { css, html, LitElement } from 'lit';
import { formatTime } from '../utils/display.js';

export class ActivityCard extends LitElement {
	static properties = {
		name: { type: String },
		category: { type: String },
		frequency: { type: String },
		preferredTime: { type: String, attribute: 'preferred-time' },
		status: { type: String }
	};

	declare name: string;
	declare category: string;
	declare frequency: string;
	declare preferredTime: string;
	declare status: string;

	constructor() {
		super();
		this.name = '';
		this.category = '';
		this.frequency = '';
		this.preferredTime = '';
		this.status = '';
	}

	static styles = css`
		:host { display: block; }
		article { background: white; border: 1px solid #dce4e1; border-radius: 16px; padding: 1.15rem; box-shadow: 0 8px 24px rgba(16, 52, 43, 0.06); }
		h3 { color: #173e35; font: 700 1.12rem/1.25 system-ui, sans-serif; margin: 0 0 0.35rem; }
		.meta { color: #5b706a; font: 500 0.9rem/1.5 system-ui, sans-serif; margin: 0; }
		.row { align-items: center; display: flex; justify-content: space-between; gap: 0.8rem; }
		.status { border-radius: 999px; font: 700 0.78rem/1 system-ui, sans-serif; padding: 0.45rem 0.65rem; }
		.status.done { background: #e7f6ef; color: #176048; }
		.status.missed { background: #fff0ef; color: #8c2e27; }
		.status.not-marked { background: #eef2f1; color: #536a64; }
		.actions { border-top: 1px solid #edf1ef; margin-top: 1rem; padding-top: 0.9rem; }
	`;

	render() {
		return html`
			<article>
				<div class="row">
					<div>
						<h3>${this.name}</h3>
						<p class="meta">${this.category} · ${this.frequency}</p>
					</div>
					${this.status ? html`<span class="status ${this.status.toLowerCase().replace(' ', '-')}">${this.status}</span>` : null}
				</div>
				<p class="meta">Preferred time: ${formatTime(this.preferredTime)}</p>
				<div class="actions"><slot name="actions"></slot></div>
			</article>
		`;
	}
}
if (typeof customElements !== 'undefined' && !customElements.get('activity-card')) {
	customElements.define('activity-card', ActivityCard);
}
declare global {
	interface HTMLElementTagNameMap {
		'activity-card': ActivityCard;
	}
}
