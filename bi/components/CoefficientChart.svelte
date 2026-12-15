<script context="module">
	export const evidenceInclude = true;
</script>

<script>
	import { Query } from '@evidence-dev/sdk/usql';
	import { onDestroy } from 'svelte';

	export let data;
	export let title = 'Standardized coefficients with 95% Newey-West intervals';

	let source = [];
	let unsub = () => {};
	let subscribed = null;

	function adopt(value) {
		if (value === subscribed) return;
		unsub();
		subscribed = value;
		if (Query.isQuery(value)) {
			value.fetch();
			unsub = value.subscribe((next) => {
				source = next && next.length ? Array.from(next) : [];
			});
			return;
		}
		source = Array.isArray(value) ? value : [];
		unsub = () => {};
	}

	$: adopt(data);
	onDestroy(() => unsub());

	const blue = '#0072B2';
	const ink = '#1f2933';
	const zero = '#4b5563';
	const grid = '#e5e7eb';

	function rowsOf(loaded) {
		if (!loaded) return [];
		const rows = Array.isArray(loaded) ? loaded : Array.from(loaded);
		return rows
			.map((row) => ({
				name: String(row.driver_name),
				estimate: Number(row.beta_sd),
				low: Number(row.ci_low),
				high: Number(row.ci_high),
				order: Number(row.sort_order)
			}))
			.filter((row) => Number.isFinite(row.estimate))
			.sort((left, right) => left.order - right.order);
	}

	function layout(rows) {
		const width = 760;
		const left = 220;
		const right = 24;
		const top = 16;
		const bottom = 42;
		const rowHeight = 32;
		const height = top + bottom + Math.max(rows.length, 1) * rowHeight;
		const values = rows.flatMap((row) => [row.low, row.high, row.estimate, 0]);
		const rawMin = Math.min(...values, 0);
		const rawMax = Math.max(...values, 0);
		const pad = Math.max((rawMax - rawMin) * 0.08, 0.002);
		const min = rawMin - pad;
		const max = rawMax + pad;
		const plot = width - left - right;
		const xOf = (value) => left + ((value - min) / (max - min)) * plot;
		const ticks = [0, 1, 2, 3, 4].map((step) => min + ((max - min) * step) / 4);
		const summary = rows
			.map(
				(row) =>
					`${row.name}: ${(row.estimate * 100).toFixed(1)} percentage points, interval ${(row.low * 100).toFixed(1)} to ${(row.high * 100).toFixed(1)}`
			)
			.join('. ');
		return { width, height, left, top, rowHeight, xOf, ticks, zeroX: xOf(0), summary };
	}

	function points(value) {
		return (value * 100).toFixed(1);
	}

	$: rows = rowsOf(source);
	$: chart = rows.length ? layout(rows) : null;
</script>

{#if !chart}
	<p>No coefficients were returned for this selection.</p>
{:else}
	<svg
		viewBox={`0 0 ${chart.width} ${chart.height}`}
		width="100%"
		role="img"
		aria-label={`${title}. Excess return per one-standard-deviation move. ${chart.summary}.`}
	>
		<title>{title}</title>
		{#each chart.ticks as tick}
			<line
				x1={chart.xOf(tick)}
				x2={chart.xOf(tick)}
				y1={chart.top}
				y2={chart.height - 36}
				stroke={grid}
			/>
			<text
				x={chart.xOf(tick)}
				y={chart.height - 18}
				text-anchor="middle"
				fill={ink}
				font-size="12">{points(tick)}</text
			>
		{/each}
		<line
			x1={chart.zeroX}
			x2={chart.zeroX}
			y1={chart.top}
			y2={chart.height - 36}
			stroke={zero}
			stroke-dasharray="3 3"
		/>
		{#each rows as row, index}
			{@const y = chart.top + index * chart.rowHeight + chart.rowHeight / 2}
			<text x="8" y={y + 4} fill={ink} font-size="13">{row.name}</text>
			<line
				x1={chart.xOf(row.low)}
				x2={chart.xOf(row.high)}
				y1={y}
				y2={y}
				stroke={blue}
				stroke-width="2"
			/>
			<line
				x1={chart.xOf(row.low)}
				x2={chart.xOf(row.low)}
				y1={y - 5}
				y2={y + 5}
				stroke={blue}
				stroke-width="2"
			/>
			<line
				x1={chart.xOf(row.high)}
				x2={chart.xOf(row.high)}
				y1={y - 5}
				y2={y + 5}
				stroke={blue}
				stroke-width="2"
			/>
			<circle cx={chart.xOf(row.estimate)} cy={y} r="5" fill={blue} />
		{/each}
		<text
			x={(chart.width + 196) / 2}
			y={chart.height - 2}
			text-anchor="middle"
			fill={ink}
			font-size="12">Percentage points of monthly excess return per one-standard-deviation move</text
		>
	</svg>
{/if}
