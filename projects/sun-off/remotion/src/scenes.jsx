import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, interpolate, staticFile} from 'remotion';

// ---- Sun Off palette (SCRIPT-NOTES.md). Blue owns the film; ember appears
// only when the sun is leaving or returning. No gold, no lapis, no papyrus. ----
const NIGHT = '#0B1B33';
const STEEL = '#274156';
const FROST = '#E8F1F8';
const EMBER = '#E85D1F';
const EMBER2 = '#FF7A2F';
const DEEPRED = '#8F1D1D';
const PAPER = '#E8F1F8'; // frost-white paper (cold, not papyrus)
const INK = '#0B1B33';
const SHADOW = '#05080F';

const FONT = "'Noto Sans', Arial, sans-serif";

// ---- Narration band (D1, locked): keeps the test's visual look but carries NO
// spoken words — words appear ONLY as burned-in captions. The band shows a short
// structural chapter label (HOUR 0 / HOUR 6 / THE TWIST ...), never narration. ----
const bandStyle = {
	position: 'absolute',
	left: 0,
	right: 0,
	bottom: 10,
	backgroundColor: 'rgba(11,27,51,0.94)',
	borderTop: `6px solid ${EMBER}`,
	padding: '30px 90px 34px',
	color: '#fff',
	fontSize: 40,
	fontWeight: 800,
	letterSpacing: 3,
	lineHeight: 1.35,
	textAlign: 'center',
	minHeight: 190,
	boxSizing: 'border-box',
	zIndex: 10,
	display: 'flex',
	alignItems: 'center',
	justifyContent: 'center',
};

export const Band = ({label}) =>
	label ? <div style={bandStyle}>{label}</div> : null;

const paperStyle = {
	position: 'absolute',
	inset: 0,
	backgroundColor: PAPER,
	backgroundImage:
		'linear-gradient(rgba(39,65,86,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(39,65,86,0.08) 1px, transparent 1px)',
	backgroundSize: '80px 80px',
};

// ---- Endpoint-growing X (NEVER dashes): two lines whose END POINTS grow.
// Same construction as the test's FireXScene. X completes ~18f after trigger. ----
export const XOverlay = ({frame, trigger}) => {
	const l1 = interpolate(frame, [trigger, trigger + 12], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const l2 = interpolate(frame, [trigger + 6, trigger + 18], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const x2a = 2 + 96 * l1;
	const y2a = 6 + 88 * l1;
	const x2b = 98 - 96 * l2;
	const y2b = 6 + 88 * l2;
	return (
		<svg
			viewBox="0 0 100 100"
			preserveAspectRatio="none"
			style={{
				position: 'absolute',
				inset: '-8% -6%',
				width: '112%',
				height: '116%',
				pointerEvents: 'none',
			}}
		>
			<line
				x1="2"
				y1="6"
				x2={x2a}
				y2={y2a}
				stroke={EMBER}
				strokeWidth="10"
				strokeLinecap="round"
				vectorEffect="non-scaling-stroke"
			/>
			<line
				x1="98"
				y1="6"
				x2={x2b}
				y2={y2b}
				stroke={EMBER}
				strokeWidth="10"
				strokeLinecap="round"
				vectorEffect="non-scaling-stroke"
			/>
		</svg>
	);
};

const PaperShell = ({band, children}) => (
	<AbsoluteFill>
		<div style={paperStyle} />
		<div
			style={{
				position: 'absolute',
				inset: 0,
				display: 'flex',
				flexDirection: 'column',
				alignItems: 'center',
				justifyContent: 'center',
				padding: '0 140px 220px',
				textAlign: 'center',
			}}
		>
			{children}
		</div>
		<Band label={band} />
	</AbsoluteFill>
);

// ---- Full-frame still, slow Ken Burns, sepia like the test ----
export const ImageScene = ({frame, local, img, band}) => {
	const scale = interpolate(local, [0, 200], [1.0, 1.08], {
		extrapolateRight: 'clamp',
	});
	return (
		<AbsoluteFill>
			<div
				style={{
					position: 'absolute',
					inset: -70,
					transform: `scale(${scale})`,
					filter: 'sepia(0.35) saturate(0.95)',
				}}
			>
				<Img
					src={staticFile(`stills/${img}`)}
					style={{width: '100%', height: '100%', objectFit: 'cover'}}
				/>
			</div>
			<Band label={band} />
		</AbsoluteFill>
	);
};

// ---- Real engine map clip (NO sepia — finished video asset, already graded).
// startFrom = the scene's first film frame, so the clip plays from its frame 0
// when the scene starts. ----
export const MapClipScene = ({frame, local, map, start, band}) => (
	<AbsoluteFill>
		<OffthreadVideo
			src={staticFile(`maps/${map}.mp4`)}
			muted
			startFrom={start}
			style={{width: '100%', height: '100%', objectFit: 'cover'}}
		/>
		<Band label={band} />
	</AbsoluteFill>
);

// ---- Paper cut 1+2: 8 minutes 20 seconds / 150 million km / 300,000 km/s ----
// Headline appears on "eight" (L11); the distance lines appear on "fifty" (L12).
export const Clock150Scene = ({frame, trigEight, trigFifty, band}) => {
	const head = interpolate(frame, [trigEight, trigEight + 10], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const dist = interpolate(frame, [trigFifty, trigFifty + 10], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	return (
		<PaperShell band={band}>
			<svg viewBox="0 0 200 200" style={{width: 190, marginBottom: 24}}>
				<circle cx="100" cy="100" r="92" fill="none" stroke={STEEL} strokeWidth="10" />
				<line x1="100" y1="100" x2="100" y2="30" stroke={INK} strokeWidth="10" strokeLinecap="round" />
				<line x1="100" y1="100" x2="100" y2="30" stroke={INK} strokeWidth="10" strokeLinecap="round" />
				<circle cx="100" cy="100" r="10" fill={EMBER} />
			</svg>
			<div style={{fontSize: 104, fontWeight: 900, color: INK, lineHeight: 1.1, opacity: head}}>
				8 MINUTES
				<br />
				20 SECONDS
			</div>
			<div style={{marginTop: 40, fontSize: 58, fontWeight: 900, color: STEEL, lineHeight: 1.3, opacity: dist}}>
				150 MILLION KM AWAY
				<br />
				300,000 KM PER SECOND
			</div>
		</PaperShell>
	);
};

// ---- Paper cut 3: the Moon goes a second later ----
// "1 SECOND" appears on "second" (L19).
export const Moon1sScene = ({frame, trig, band}) => {
	const big = interpolate(frame, [trig, trig + 10], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	return (
		<PaperShell band={band}>
			<svg viewBox="0 0 200 200" style={{width: 170, marginBottom: 20}}>
				<circle cx="100" cy="100" r="80" fill={FROST} stroke={STEEL} strokeWidth="8" />
				<circle cx="75" cy="80" r="16" fill={STEEL} opacity="0.35" />
				<circle cx="120" cy="120" r="22" fill={STEEL} opacity="0.35" />
			</svg>
			<div style={{fontSize: 92, fontWeight: 900, color: INK, lineHeight: 1.15}}>
				THE MOON GOES TOO
			</div>
			<div style={{marginTop: 36, fontSize: 120, fontWeight: 900, color: EMBER, opacity: big}}>
				1 SECOND
			</div>
			<div style={{marginTop: 24, fontSize: 52, fontWeight: 700, color: STEEL, opacity: big}}>
				384,400 KM AWAY — ITS LAST LIGHT
			</div>
		</PaperShell>
	);
};

// ---- Paper cut 4: desert 15–25C vs coast 5–10C ----
// Desert thermometer falls fast on "fifteen" (L28); coast falls slowly on "five" (L29).
export const ThermoScene = ({frame, trigDesert, trigCoast, band}) => {
	const desertH = interpolate(frame, [trigDesert, trigDesert + 90], [380, 90], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const coastH = interpolate(frame, [trigCoast, trigCoast + 150], [380, 260], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const col = (h, color) => (
		<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', width: 300}}>
			<div
				style={{
					width: 70,
					height: 400,
					border: `8px solid ${STEEL}`,
					borderRadius: 40,
					position: 'relative',
					overflow: 'hidden',
					backgroundColor: '#fff',
				}}
			>
				<div
					style={{
						position: 'absolute',
						bottom: 0,
						left: 0,
						right: 0,
						height: h,
						backgroundColor: color,
					}}
				/>
			</div>
		</div>
	);
	return (
		<PaperShell band={band}>
			<div style={{fontSize: 72, fontWeight: 900, color: INK, lineHeight: 1.15, marginBottom: 48}}>
				ONE NIGHT, TWO VERY DIFFERENT FALLS
			</div>
			<div style={{display: 'flex', gap: 220, alignItems: 'flex-start'}}>
				<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
					{col(desertH, EMBER)}
					<div style={{marginTop: 28, fontSize: 54, fontWeight: 900, color: INK}}>DESERT</div>
					<div style={{marginTop: 8, fontSize: 48, fontWeight: 800, color: EMBER}}>15–25&deg;C</div>
				</div>
				<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
					{col(coastH, STEEL)}
					<div style={{marginTop: 28, fontSize: 54, fontWeight: 900, color: INK}}>COAST</div>
					<div style={{marginTop: 8, fontSize: 48, fontWeight: 800, color: STEEL}}>5–10&deg;C</div>
				</div>
			</div>
		</PaperShell>
	);
};

// ---- Paper cut 5: electricity mix bar chart + X over "solar = all the power" ----
// Bars grow in over the first frames; the X completes on "seven" (L50).
export const PowerBarsScene = ({frame, local, trigSeven, band}) => {
	const rows = [
		{label: 'SOLAR', value: 7, color: EMBER2},
		{label: 'COAL', value: 34, color: STEEL},
		{label: 'GAS', value: 22, color: STEEL},
		{label: 'NUCLEAR', value: 9, color: STEEL},
	];
	return (
		<PaperShell band={band}>
			<div style={{fontSize: 72, fontWeight: 900, color: INK, lineHeight: 1.15, marginBottom: 44}}>
				WHAT KEEPS THE LIGHTS ON
			</div>
			<div style={{width: 1300}}>
				{rows.map((r, i) => {
					const w = interpolate(local, [i * 10, 24 + i * 10], [0, (r.value / 34) * 100], {
						extrapolateLeft: 'clamp',
						extrapolateRight: 'clamp',
					});
					return (
						<div key={r.label} style={{display: 'flex', alignItems: 'center', marginBottom: 26}}>
							<div style={{width: 240, textAlign: 'right', fontSize: 44, fontWeight: 900, color: INK, marginRight: 28}}>
								{r.label}
							</div>
							<div style={{flex: 1, height: 56, backgroundColor: 'rgba(39,65,86,0.12)'}}>
								<div style={{width: `${w}%`, height: '100%', backgroundColor: r.color}} />
							</div>
							<div style={{width: 170, textAlign: 'left', fontSize: 44, fontWeight: 900, color: INK, marginLeft: 24}}>
								{r.value} / 100
							</div>
						</div>
					);
				})}
			</div>
			<div style={{position: 'relative', marginTop: 44, fontSize: 64, fontWeight: 900, color: INK}}>
				SOLAR = ALL THE POWER
				<XOverlay frame={frame} trigger={trigSeven} />
			</div>
		</PaperShell>
	);
};

// ---- Generic paper X cut scene (cuts 6, 7, 8, 9, 10) ----
// Claim + endpoint-growing X completing on the trigger word; the true statement
// fades in once the X is complete.
export const XScene = ({frame, trigger, claim, sub, band}) => {
	const subOp = interpolate(frame, [trigger + 18, trigger + 30], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	return (
		<PaperShell band={band}>
			<div style={{position: 'relative', fontSize: 96, fontWeight: 900, color: INK, lineHeight: 1.15, maxWidth: 1600}}>
				{claim}
				<XOverlay frame={frame} trigger={trigger} />
			</div>
			<div style={{marginTop: 56, fontSize: 56, fontWeight: 900, color: STEEL, lineHeight: 1.3, opacity: subOp}}>
				{sub}
			</div>
		</PaperShell>
	);
};

// ---- Chapter card: HOUR 18 ----
export const ChapterScene = ({headline, sub, band}) => (
	<PaperShell band={band}>
		<div style={{fontSize: 190, fontWeight: 900, color: INK, letterSpacing: 4}}>{headline}</div>
		<div style={{marginTop: 32, fontSize: 64, fontWeight: 800, color: STEEL, letterSpacing: 6}}>{sub}</div>
	</PaperShell>
);

// ---- Paper cut 11: the 24-hour clock ----
// The hand sweeps the whole dial across the scene (Hour 0 -> Hour 24); the
// countdown flips from 23:55 to 24:00 near the end.
export const Clock24Scene = ({frame, local, len, band}) => {
	const angle = interpolate(local, [0, len], [0, 360], {
		extrapolateRight: 'clamp',
	});
	const show2400 = interpolate(local, [len - 45, len - 30], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const show2355 = 1 - show2400;
	const marks = [
		{label: 'HOUR 0', deg: 0},
		{label: 'HOUR 1', deg: 15},
		{label: 'HOUR 6', deg: 90},
		{label: 'HOUR 18', deg: 270},
		{label: 'HOUR 24', deg: 360},
	];
	return (
		<PaperShell band={band}>
			<div style={{fontSize: 72, fontWeight: 900, color: INK, marginBottom: 36}}>
				HOUR 24 IS ALMOST HERE
			</div>
			<div style={{position: 'relative', width: 560, height: 560}}>
				<svg viewBox="0 0 560 560" style={{width: '100%', height: '100%'}}>
					<circle cx="280" cy="280" r="260" fill="#fff" stroke={STEEL} strokeWidth="10" />
					{marks.map((m) => {
						const rad = ((m.deg - 90) * Math.PI) / 180;
						const x1 = 280 + 225 * Math.cos(rad);
						const y1 = 280 + 225 * Math.sin(rad);
						const x2 = 280 + 250 * Math.cos(rad);
						const y2 = 280 + 250 * Math.sin(rad);
						return <line key={m.label} x1={x1} y1={y1} x2={x2} y2={y2} stroke={INK} strokeWidth="10" strokeLinecap="round" />;
					})}
					<g transform={`rotate(${angle} 280 280)`}>
						<line x1="280" y1="280" x2="280" y2="70" stroke={EMBER} strokeWidth="14" strokeLinecap="round" />
					</g>
					<circle cx="280" cy="280" r="16" fill={INK} />
				</svg>
				{marks.map((m) => {
					const rad = ((m.deg - 90) * Math.PI) / 180;
					const x = 280 + 305 * Math.cos(rad);
					const y = 280 + 305 * Math.sin(rad);
					return (
						<div
							key={m.label}
							style={{
								position: 'absolute',
								left: x,
								top: y,
								transform: 'translate(-50%, -50%)',
								fontSize: 30,
								fontWeight: 900,
								color: STEEL,
								whiteSpace: 'nowrap',
							}}
						>
							{m.label}
						</div>
					);
				})}
			</div>
			<div style={{marginTop: 40, fontSize: 64, fontWeight: 900, color: INK, height: 80}}>
				<span style={{opacity: show2355}}>23 : 55</span>
				<span style={{opacity: show2400, color: EMBER, marginLeft: show2355 > 0.5 ? 0 : -160}}>24 : 00</span>
			</div>
		</PaperShell>
	);
};

// ---- Paper cut 12: something passed in front of it ----
// Sun — dark shape — Earth diagram. The "?" over the dark shape appears on
// "Something" (L100); no X — the story leaves it unanswered.
export const DarkShapeScene = ({frame, trig, band}) => {
	const q = interpolate(frame, [trig, trig + 10], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const subOp = interpolate(frame, [trig + 20, trig + 32], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	return (
		<PaperShell band={band}>
			<div style={{fontSize: 84, fontWeight: 900, color: INK, lineHeight: 1.15, marginBottom: 56}}>
				SOMETHING PASSED IN FRONT OF IT
			</div>
			<div style={{display: 'flex', alignItems: 'center', gap: 70}}>
				<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
					<svg viewBox="0 0 200 200" style={{width: 220}}>
						<circle cx="100" cy="100" r="88" fill={EMBER2} stroke={DEEPRED} strokeWidth="8" />
					</svg>
					<div style={{marginTop: 20, fontSize: 48, fontWeight: 900, color: INK}}>SUN</div>
				</div>
				<div style={{fontSize: 110, fontWeight: 900, color: STEEL}}>&rarr;</div>
				<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', position: 'relative'}}>
					<svg viewBox="0 0 200 200" style={{width: 220}}>
						<circle cx="100" cy="100" r="88" fill={SHADOW} stroke={INK} strokeWidth="8" />
					</svg>
					<div
						style={{
							position: 'absolute',
							top: '38%',
							left: '50%',
							transform: 'translate(-50%, -50%)',
							fontSize: 130,
							fontWeight: 900,
							color: FROST,
							opacity: q,
						}}
					>
						?
					</div>
					<div style={{marginTop: 20, fontSize: 48, fontWeight: 900, color: INK}}>WHAT?</div>
				</div>
				<div style={{fontSize: 110, fontWeight: 900, color: STEEL}}>&rarr;</div>
				<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
					<svg viewBox="0 0 200 200" style={{width: 220}}>
						<circle cx="100" cy="100" r="88" fill={STEEL} stroke={NIGHT} strokeWidth="8" />
					</svg>
					<div style={{marginTop: 20, fontSize: 48, fontWeight: 900, color: INK}}>EARTH</div>
				</div>
			</div>
			<div style={{marginTop: 56, fontSize: 52, fontWeight: 800, color: STEEL, opacity: subOp}}>
				NO ONE KNOWS WHAT IT WAS
			</div>
		</PaperShell>
	);
};

// ---- End card: bright sky still + film title (NOT narration words) ----
export const EndScene = ({frame, local, img}) => {
	const scale = interpolate(local, [0, 320], [1.08, 1.0], {
		extrapolateRight: 'clamp',
	});
	const titleOpacity = interpolate(local, [0, 15], [0, 1], {
		extrapolateRight: 'clamp',
	});
	return (
		<AbsoluteFill>
			<div
				style={{
					position: 'absolute',
					inset: -70,
					transform: `scale(${scale})`,
					filter: 'sepia(0.35) saturate(0.95)',
				}}
			>
				<Img
					src={staticFile(`stills/${img}`)}
					style={{width: '100%', height: '100%', objectFit: 'cover'}}
				/>
			</div>
			<div
				style={{
					position: 'absolute',
					top: 120,
					left: '50%',
					transform: 'translateX(-50%)',
					backgroundColor: 'rgba(232,241,248,0.94)',
					border: `6px solid ${EMBER}`,
					padding: '36px 60px',
					textAlign: 'center',
					opacity: titleOpacity,
					zIndex: 10,
				}}
			>
				<div
					style={{
						fontSize: 64,
						fontWeight: 900,
						color: NIGHT,
						lineHeight: 1.15,
						letterSpacing: 1,
						whiteSpace: 'nowrap',
					}}
				>
					WHAT IF THE SUN TURNED
					<br />
					OFF FOR ONE DAY?
				</div>
			</div>
		</AbsoluteFill>
	);
};
