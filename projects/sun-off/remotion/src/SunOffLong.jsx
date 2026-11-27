import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {
	ImageScene,
	MapClipScene,
	Clock150Scene,
	Moon1sScene,
	ThermoScene,
	PowerBarsScene,
	XScene,
	ChapterScene,
	Clock24Scene,
	DarkShapeScene,
	EndScene,
	Band,
} from './scenes';

const NIGHT = '#0B1B33';
const STEEL = '#274156';
const EMBER = '#E85D1F';

// SCENES injected by the build script from manifest.json (scene-aligned,
// frame ranges from words.json line timings). DO NOT hand-edit ranges here.
const SCENES = [
	{
		"id": 1,
		"start": 0,
		"end": 1681,
		"kind": "image",
		"band": "HOUR 0 \u2014 NOON, BUT MIDNIGHT",
		"img": "i_bedroom_dark.jpg"
	},
	{
		"id": 2,
		"start": 1681,
		"end": 2078,
		"kind": "paper-clock150",
		"band": "THE LAST LIGHT",
		"trigEight": 1786,
		"trigFifty": 1902
	},
	{
		"id": 3,
		"start": 2078,
		"end": 2387,
		"kind": "map",
		"band": "THE LAST LIGHT",
		"map": "sun-earth-light-path"
	},
	{
		"id": 4,
		"start": 2387,
		"end": 2726,
		"kind": "map",
		"band": "THE LAST LIGHT",
		"map": "globe-open"
	},
	{
		"id": 5,
		"start": 2726,
		"end": 3045,
		"kind": "image",
		"band": "THE LAST LIGHT",
		"img": "i_sunset_street.jpg"
	},
	{
		"id": 6,
		"start": 3045,
		"end": 3423,
		"kind": "paper-moon1s",
		"band": "THE LAST LIGHT",
		"trig": 3046
	},
	{
		"id": 7,
		"start": 3423,
		"end": 3941,
		"kind": "image",
		"band": "THE LAST LIGHT",
		"img": "i_starry_sky.jpg"
	},
	{
		"id": 8,
		"start": 3941,
		"end": 4589,
		"kind": "image",
		"band": "HOUR 1",
		"img": "i_desert_night.jpg"
	},
	{
		"id": 9,
		"start": 4589,
		"end": 4991,
		"kind": "paper-thermo",
		"band": "HOUR 1",
		"trigDesert": 4649,
		"trigCoast": 4897
	},
	{
		"id": 10,
		"start": 4991,
		"end": 5278,
		"kind": "image",
		"band": "HOUR 1",
		"img": "i_dark_house.jpg"
	},
	{
		"id": 11,
		"start": 5278,
		"end": 5787,
		"kind": "image",
		"band": "HOUR 1",
		"img": "i_traffic_jam.jpg"
	},
	{
		"id": 12,
		"start": 5787,
		"end": 5962,
		"kind": "paper-x",
		"band": "HOUR 1",
		"triggerF": 5807,
		"claim": "PLANES FALL OUT OF THE SKY",
		"sub": "PILOTS LAND IN DARKNESS EVERY NIGHT"
	},
	{
		"id": 13,
		"start": 5962,
		"end": 6166,
		"kind": "image",
		"band": "HOUR 1",
		"img": "i_plane_landing.jpg"
	},
	{
		"id": 14,
		"start": 6166,
		"end": 6872,
		"kind": "image",
		"band": "HOUR 1",
		"img": "i_control_tower.jpg"
	},
	{
		"id": 15,
		"start": 6872,
		"end": 7230,
		"kind": "image",
		"band": "HOUR 1",
		"img": "i_phone_map.jpg"
	},
	{
		"id": 16,
		"start": 7230,
		"end": 7476,
		"kind": "map",
		"band": "HOUR 1",
		"map": "moon-tides"
	},
	{
		"id": 17,
		"start": 7476,
		"end": 7774,
		"kind": "image",
		"band": "HOUR 1",
		"img": "i_dark_city.jpg"
	},
	{
		"id": 18,
		"start": 7774,
		"end": 8286,
		"kind": "image",
		"band": "HOUR 6",
		"img": "i_tower_blocks.jpg"
	},
	{
		"id": 19,
		"start": 8286,
		"end": 8690,
		"kind": "paper-powerbars",
		"band": "HOUR 6",
		"trigSeven": 8321
	},
	{
		"id": 20,
		"start": 8690,
		"end": 9072,
		"kind": "image",
		"band": "HOUR 6",
		"img": "i_power_station.jpg"
	},
	{
		"id": 21,
		"start": 9072,
		"end": 10041,
		"kind": "image",
		"band": "HOUR 6",
		"img": "i_blackout.jpg"
	},
	{
		"id": 22,
		"start": 10041,
		"end": 10498,
		"kind": "image",
		"band": "HOUR 6",
		"img": "i_frost_car.jpg"
	},
	{
		"id": 23,
		"start": 10498,
		"end": 11056,
		"kind": "paper-x",
		"band": "HOUR 6",
		"triggerF": 10519,
		"claim": "THE PLANTS DIE IN ONE DAY",
		"sub": "THEY LIVE ON STORED FOOD"
	},
	{
		"id": 24,
		"start": 11056,
		"end": 11645,
		"kind": "image",
		"band": "HOUR 6",
		"img": "i_dark_forest.jpg"
	},
	{
		"id": 25,
		"start": 11645,
		"end": 11965,
		"kind": "image",
		"band": "HOUR 6",
		"img": "i_closed_shops.jpg"
	},
	{
		"id": 26,
		"start": 11965,
		"end": 12281,
		"kind": "chapter",
		"band": "HOUR 18",
		"headline": "HOUR 18",
		"sub": "THE LONGEST NIGHT"
	},
	{
		"id": 27,
		"start": 12281,
		"end": 12649,
		"kind": "image",
		"band": "HOUR 18",
		"img": "i_bedroom_dark.jpg"
	},
	{
		"id": 28,
		"start": 12649,
		"end": 13219,
		"kind": "image",
		"band": "HOUR 18",
		"img": "i_frost_window.jpg"
	},
	{
		"id": 29,
		"start": 13219,
		"end": 13617,
		"kind": "paper-x",
		"band": "HOUR 18",
		"triggerF": 13325,
		"claim": "THE EARTH FREEZES IN 24 HOURS",
		"sub": "BELOW FREEZING TAKES ABOUT A WEEK"
	},
	{
		"id": 30,
		"start": 13617,
		"end": 14011,
		"kind": "image",
		"band": "HOUR 18",
		"img": "i_empty_street.jpg"
	},
	{
		"id": 31,
		"start": 14011,
		"end": 14374,
		"kind": "image",
		"band": "HOUR 18",
		"img": "i_empty_shop.jpg"
	},
	{
		"id": 32,
		"start": 14374,
		"end": 14945,
		"kind": "paper-x",
		"band": "HOUR 18",
		"triggerF": 14588,
		"claim": "THE SUN EXPLODED",
		"sub": "THE SUN NEVER WENT OUT"
	},
	{
		"id": 33,
		"start": 14945,
		"end": 16163,
		"kind": "image",
		"band": "HOUR 18",
		"img": "i_radio_studio.jpg"
	},
	{
		"id": 34,
		"start": 16163,
		"end": 16695,
		"kind": "paper-clock24",
		"band": "HOUR 24"
	},
	{
		"id": 35,
		"start": 16695,
		"end": 17196,
		"kind": "image",
		"band": "HOUR 24 \u2014 THE RETURN",
		"img": "i_sun_return.jpg"
	},
	{
		"id": 36,
		"start": 17196,
		"end": 17541,
		"kind": "paper-darkshape",
		"band": "HOUR 24 \u2014 THE TWIST",
		"trig": 17360
	},
	{
		"id": 37,
		"start": 17541,
		"end": 18002,
		"kind": "paper-x",
		"band": "HOUR 24 \u2014 THE TWIST",
		"triggerF": 17546,
		"claim": "IT WAS THE MOON",
		"sub": "7.5 MINUTES MAX \u2014 A REAL ECLIPSE IS NARROW"
	},
	{
		"id": 38,
		"start": 18002,
		"end": 18669,
		"kind": "map",
		"band": "HOUR 24 \u2014 THE TWIST",
		"map": "earth-shadow"
	},
	{
		"id": 39,
		"start": 18669,
		"end": 19174,
		"kind": "image",
		"band": "HOUR 24 \u2014 THE TWIST",
		"img": "i_sunny_sky.jpg"
	},
	{
		"id": 40,
		"start": 19174,
		"end": 19494,
		"kind": "end",
		"band": "WHAT IF THE SUN TURNED OFF FOR ONE DAY?",
		"img": "i_sunny_sky.jpg"
	}
];

export const SunOffLong = () => {
	const frame = useCurrentFrame();
	const scene =
		SCENES.find((s) => frame >= s.start && frame < s.end) ||
		SCENES[SCENES.length - 1];
	const local = frame - scene.start;

	return (
		<AbsoluteFill
			style={{
				backgroundColor: '#E8F1F8',
				fontFamily: "'Noto Sans', Arial, sans-serif",
			}}
		>
			<Audio src={staticFile('voice.wav')} />
			{scene.kind === 'image' && (
				<ImageScene frame={frame} local={local} img={scene.img} band={scene.band} />
			)}
			{scene.kind === 'map' && (
				<MapClipScene frame={frame} local={local} map={scene.map} start={scene.start} band={scene.band} />
			)}
			{scene.kind === 'paper-clock150' && (
				<Clock150Scene frame={frame} trigEight={scene.trigEight} trigFifty={scene.trigFifty} band={scene.band} />
			)}
			{scene.kind === 'paper-moon1s' && (
				<Moon1sScene frame={frame} trig={scene.trig} band={scene.band} />
			)}
			{scene.kind === 'paper-thermo' && (
				<ThermoScene frame={frame} trigDesert={scene.trigDesert} trigCoast={scene.trigCoast} band={scene.band} />
			)}
			{scene.kind === 'paper-powerbars' && (
				<PowerBarsScene frame={frame} local={local} trigSeven={scene.trigSeven} band={scene.band} />
			)}
			{scene.kind === 'paper-x' && (
				<XScene frame={frame} trigger={scene.triggerF} claim={scene.claim} sub={scene.sub} band={scene.band} />
			)}
			{scene.kind === 'chapter' && (
				<ChapterScene headline={scene.headline} sub={scene.sub} band={scene.band} />
			)}
			{scene.kind === 'paper-clock24' && (
				<Clock24Scene frame={frame} local={local} len={scene.end - scene.start} band={scene.band} />
			)}
			{scene.kind === 'paper-darkshape' && (
				<DarkShapeScene frame={frame} trig={scene.trig} band={scene.band} />
			)}
			{scene.kind === 'end' && (
				<EndScene frame={frame} local={local} img={scene.img} />
			)}
			{/* Pill badge, steel blue */}
			<div
				style={{
					position: 'absolute',
					top: 28,
					left: 28,
					backgroundColor: STEEL,
					color: '#fff',
					fontWeight: 800,
					fontSize: 28,
					letterSpacing: 5,
					padding: '12px 28px',
					borderRadius: 999,
					zIndex: 20,
				}}
			>
				SUN OFF
			</div>
			{/* Progress bar, thin ember along the bottom */}
			<div
				style={{
					position: 'absolute',
					left: 0,
					right: 0,
					bottom: 0,
					height: 10,
					backgroundColor: 'rgba(39,65,86,0.35)',
					zIndex: 20,
				}}
			>
				<div
					style={{
						height: '100%',
						width: `${(frame / 19493) * 100}%`,
						backgroundColor: EMBER,
					}}
				/>
			</div>
		</AbsoluteFill>
	);
};
