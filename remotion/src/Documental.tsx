/**
 * Vídeo largo semanal «lo que dijo de verdad» (estilo del vídeo de Einstein, 1 dic 2026). 1920x1080.
 * Los datos los prepara videos/documental.py (voz, tiempos, fotos). Cada bloque = un trozo de voz con su escena:
 * retrato, cita, documento recreado, cifra, línea de tiempo, verdadero/falso o cierre.
 */
import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {AMARILLO, FPS, INTER, PLAYFAIR, PLAYFAIR_IT, ROJO, VERDE, azar, pop, rampa} from './base';

export type Visual =
	| {tipo: 'retrato'; foto?: string | null; pie?: string; foco?: [number, number]; aspecto?: number}
	| {tipo: 'cita'; texto: string; autor?: string; sello?: string; selloColor?: 'rojo' | 'verde' | 'amarillo'}
	| {tipo: 'documento'; cabecera: string; fecha?: string; texto: string; resalta?: string}
	| {tipo: 'cifra'; num: string; rotulo: string}
	| {tipo: 'linea'; hitos: {anio: string; texto: string}[]; activo: number}
	| {tipo: 'vf'; n: number; afirmacion: string; revela?: boolean; respuesta?: boolean; explica?: string}
	| {tipo: 'cierre'; texto: string};

export type Bloque = {desde: number; dur: number; v: Visual; sub: string[]; capitulo?: string; vozDur: number};

export type DatosDocumental = {
	titulo: string;
	total: number;
	audios: {src: string; desde: number}[];
	musica: string;
	bloques: Bloque[];
};

export const duracionDocumental = (d: DatosDocumental) => Math.round(d.total * FPS);

const FONDO = '#0B1220';
const PAPEL = '#EFE4CC';
const TINTA = '#2B2118';
const colorSello = {rojo: ROJO, verde: VERDE, amarillo: AMARILLO};

// ---------------------------------------------------------------- fondo
const Fondo: React.FC<{t: number}> = ({t}) => (
	<AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, #16233B 0%, ${FONDO} 70%)`}}>
		{[0, 1, 2, 3, 4, 5].map((k) => (
			<div
				key={k}
				style={{
					position: 'absolute',
					left: `${azar(k * 3 + 1) * 100}%`,
					top: `${(azar(k * 7 + 2) * 100 + t * (1 + azar(k) * 1.5)) % 110}%`,
					width: 6 + azar(k + 9) * 10,
					height: 6 + azar(k + 9) * 10,
					borderRadius: 99,
					background: AMARILLO,
					opacity: 0.07 + azar(k + 4) * 0.06,
				}}
			/>
		))}
	</AbsoluteFill>
);

// ---------------------------------------------------------------- escenas
const Retrato: React.FC<{v: Extract<Visual, {tipo: 'retrato'}>; t: number; dur: number}> = ({v, t, dur}) => {
	const f = Math.min(t / Math.max(dur, 1), 1);
	const [fx, fy] = v.foco ?? [0.5, 0.35];
	return (
		<AbsoluteFill>
			{v.foto && (v.aspecto ?? 2) < 1.45 ? (
				<>
					<Img
						src={staticFile(v.foto)}
						style={{position: 'absolute', inset: -60, width: 'calc(100% + 120px)', height: 'calc(100% + 120px)', objectFit: 'cover', filter: 'blur(40px) brightness(0.35)'}}
					/>
					<Img
						src={staticFile(v.foto)}
						style={{
							position: 'absolute',
							right: 190,
							top: 40,
							height: 1000,
							width: 1000 * (v.aspecto ?? 0.75),
							objectFit: 'cover',
							borderRadius: 10,
							boxShadow: '0 30px 80px rgba(0,0,0,0.7)',
							transform: `scale(${1 + f * 0.04})`,
							filter: 'grayscale(0.2) contrast(1.05)',
						}}
					/>
				</>
			) : v.foto ? (
				<>
					<Img
						src={staticFile(v.foto)}
						style={{
							position: 'absolute',
							inset: 0,
							width: '100%',
							height: '100%',
							objectFit: 'cover',
							objectPosition: `${fx * 100}% ${fy * 100}%`,
							transform: `scale(${1.06 + f * 0.1}) translate(${(f - 0.5) * -14}px, 0px)`,
							filter: 'grayscale(0.25) contrast(1.05) brightness(0.8)',
						}}
					/>
					<AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,18,32,0.25) 0%, rgba(11,18,32,0.0) 40%, rgba(11,18,32,0.85) 100%)'}} />
				</>
			) : null}
			{v.pie ? (
				<div style={{position: 'absolute', left: 120, bottom: 210, opacity: rampa(t, 0.4, 0.5), transform: `translateY(${(1 - rampa(t, 0.4, 0.5)) * 18}px)`}}>
					<div style={{width: 90, height: 6, background: AMARILLO, marginBottom: 18}} />
					<div style={{fontFamily: PLAYFAIR, fontWeight: 800, fontSize: 64, color: '#fff', textShadow: '0 4px 18px rgba(0,0,0,0.7)'}}>{v.pie}</div>
				</div>
			) : null}
		</AbsoluteFill>
	);
};

const Cita: React.FC<{v: Extract<Visual, {tipo: 'cita'}>; t: number}> = ({v, t}) => {
	const palabras = v.texto.split(' ');
	const tam = v.texto.length > 120 ? 58 : v.texto.length > 70 ? 72 : 88;
	return (
		<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', padding: '0 200px'}}>
			<div style={{fontFamily: PLAYFAIR, fontSize: 220, lineHeight: 0.6, color: AMARILLO, opacity: 0.9, alignSelf: 'flex-start', marginLeft: 20}}>“</div>
			<div style={{fontFamily: PLAYFAIR_IT, fontSize: tam, color: '#fff', textAlign: 'center', lineHeight: 1.25, fontWeight: 700}}>
				{palabras.map((p, i) => (
					<span key={i} style={{opacity: rampa(t, 0.15 + i * 0.07, 0.3), display: 'inline-block', marginRight: '0.28em', transform: `translateY(${(1 - rampa(t, 0.15 + i * 0.07, 0.3)) * 14}px)`}}>
						{p}
					</span>
				))}
			</div>
			{v.autor ? (
				<div style={{fontFamily: INTER, fontWeight: 700, fontSize: 40, color: AMARILLO, marginTop: 40, opacity: rampa(t, 0.6 + palabras.length * 0.07, 0.4), letterSpacing: 3}}>
					— {v.autor.toUpperCase()}
				</div>
			) : null}
			{v.sello ? (
				<div
					style={{
						position: 'absolute',
						right: 150,
						top: 130,
						fontFamily: INTER,
						fontWeight: 900,
						fontSize: 78,
						color: colorSello[v.selloColor ?? 'rojo'],
						border: `10px solid ${colorSello[v.selloColor ?? 'rojo']}`,
						padding: '6px 34px',
						borderRadius: 10,
						transform: `rotate(-9deg) scale(${0.6 + 0.4 * pop(t, 1.1 + palabras.length * 0.05, 0.35)})`,
						opacity: pop(t, 1.1 + palabras.length * 0.05, 0.2),
						letterSpacing: 4,
					}}
				>
					{v.sello}
				</div>
			) : null}
		</AbsoluteFill>
	);
};

const Documento: React.FC<{v: Extract<Visual, {tipo: 'documento'}>; t: number; dur: number}> = ({v, t, dur}) => {
	const trozos = v.resalta && v.texto.includes(v.resalta) ? v.texto.split(v.resalta) : [v.texto];
	const entra = pop(t, 0.1, 0.5);
	return (
		<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
			<div
				style={{
					width: 1250,
					padding: '70px 100px 80px',
					background: PAPEL,
					backgroundImage: 'radial-gradient(ellipse at 30% 20%, rgba(255,255,255,0.35), rgba(120,90,40,0.18) 100%)',
					borderRadius: 6,
					boxShadow: '0 40px 90px rgba(0,0,0,0.65)',
					transform: `translateY(${(1 - entra) * 80}px) rotate(${-1.2 + (t / Math.max(dur, 1)) * 0.8}deg) scale(${0.96 + entra * 0.04})`,
					opacity: Math.min(entra * 1.5, 1),
				}}
			>
				<div style={{fontFamily: INTER, fontWeight: 800, fontSize: 30, color: '#7A5A2A', letterSpacing: 6, textTransform: 'uppercase'}}>{v.cabecera}</div>
				{v.fecha ? <div style={{fontFamily: PLAYFAIR_IT, fontSize: 40, color: '#7A5A2A', marginTop: 8}}>{v.fecha}</div> : null}
				<div style={{height: 3, background: '#7A5A2A', opacity: 0.4, margin: '26px 0 34px'}} />
				<div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: v.texto.length > 170 ? 48 : 58, lineHeight: 1.35, color: TINTA}}>
					{trozos.map((tr, i) => (
						<React.Fragment key={i}>
							{tr}
							{i < trozos.length - 1 ? (
								<span
									style={{
										background: `linear-gradient(transparent 55%, rgba(245,197,24,${0.85 * rampa(t, 1.2, 0.7)}) 55%)`,
										padding: '0 4px',
									}}
								>
									{v.resalta}
								</span>
							) : null}
						</React.Fragment>
					))}
				</div>
			</div>
		</AbsoluteFill>
	);
};

const Cifra: React.FC<{v: Extract<Visual, {tipo: 'cifra'}>; t: number}> = ({v, t}) => (
	<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
		<div style={{fontFamily: PLAYFAIR, fontWeight: 800, fontSize: v.num.length > 8 ? 190 : 330, color: AMARILLO, lineHeight: 1, transform: `scale(${0.7 + 0.3 * pop(t, 0.1, 0.5)})`, opacity: pop(t, 0.1, 0.3), textShadow: '0 10px 40px rgba(245,197,24,0.25)'}}>
			{v.num}
		</div>
		<div style={{fontFamily: INTER, fontWeight: 700, fontSize: 56, color: '#fff', marginTop: 30, textAlign: 'center', maxWidth: 1400, lineHeight: 1.25, opacity: rampa(t, 0.6, 0.5), transform: `translateY(${(1 - rampa(t, 0.6, 0.5)) * 16}px)`}}>
			{v.rotulo}
		</div>
	</AbsoluteFill>
);

const Linea: React.FC<{v: Extract<Visual, {tipo: 'linea'}>; t: number}> = ({v, t}) => {
	const n = v.hitos.length;
	return (
		<AbsoluteFill style={{justifyContent: 'center', padding: '0 140px'}}>
			<div style={{position: 'relative', height: 520}}>
				<div style={{position: 'absolute', left: 0, right: 0, top: 150, height: 6, background: 'rgba(255,255,255,0.18)'}} />
				<div style={{position: 'absolute', left: 0, top: 150, height: 6, width: `${((v.activo + 1) / n) * 100}%`, background: AMARILLO, transition: 'none'}} />
				{v.hitos.map((h, i) => {
					const x = ((i + 0.5) / n) * 100;
					const activo = i <= v.activo;
					const actual = i === v.activo;
					const e = actual ? pop(t, 0.1, 0.45) : 1;
					return (
						<div key={i} style={{position: 'absolute', left: `${x}%`, top: 0, width: 330, marginLeft: -165, textAlign: 'center', opacity: activo ? 1 : 0.28, transform: `scale(${actual ? 0.85 + 0.15 * e : 1})`}}>
							<div style={{fontFamily: PLAYFAIR, fontWeight: 800, fontSize: 72, color: actual ? AMARILLO : '#fff', height: 120}}>{h.anio}</div>
							<div style={{width: 34, height: 34, borderRadius: 99, background: activo ? AMARILLO : '#44506A', margin: '16px auto 38px', boxShadow: actual ? '0 0 30px rgba(245,197,24,0.7)' : 'none'}} />
							<div style={{fontFamily: INTER, fontWeight: 600, fontSize: 34, color: '#fff', lineHeight: 1.3}}>{h.texto}</div>
						</div>
					);
				})}
			</div>
		</AbsoluteFill>
	);
};

const VerdaderoFalso: React.FC<{v: Extract<Visual, {tipo: 'vf'}>; t: number}> = ({v, t}) => {
	const ok = v.respuesta === true;
	const col = ok ? VERDE : ROJO;
	return (
		<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', padding: '0 180px'}}>
			<div style={{position: 'absolute', top: 90, left: 120, fontFamily: INTER, fontWeight: 900, fontSize: 40, color: AMARILLO, letterSpacing: 5}}>PREGUNTA {v.n} DE 5</div>
			<div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: v.afirmacion.length > 90 ? 62 : 76, color: '#fff', textAlign: 'center', lineHeight: 1.25, opacity: rampa(t, 0.1, 0.5)}}>{v.afirmacion}</div>
			<div style={{display: 'flex', gap: 80, marginTop: 70}}>
				{(['VERDADERO', 'FALSO'] as const).map((r) => {
					const esta = v.revela ? (r === 'VERDADERO') === ok : false;
					const c = r === 'VERDADERO' ? VERDE : ROJO;
					return (
						<div
							key={r}
							style={{
								fontFamily: INTER,
								fontWeight: 900,
								fontSize: 58,
								padding: '24px 70px',
								borderRadius: 18,
								border: `6px solid ${c}`,
								color: v.revela ? (esta ? FONDO : c) : c,
								background: v.revela && esta ? c : 'transparent',
								opacity: v.revela && !esta ? 0.3 : 1,
								transform: `scale(${v.revela && esta ? 1 + 0.08 * pop(t, 0.1, 0.4) : 1})`,
							}}
						>
							{r}
						</div>
					);
				})}
			</div>
			<div style={{fontFamily: INTER, fontWeight: 600, fontSize: 40, color: col, marginTop: 54, textAlign: 'center', maxWidth: 1400, lineHeight: 1.3, minHeight: 52, opacity: v.revela && v.explica ? rampa(t, 0.7, 0.5) : 0}}>{v.explica ?? ' '}</div>
		</AbsoluteFill>
	);
};

const Cierre: React.FC<{v: Extract<Visual, {tipo: 'cierre'}>; t: number}> = ({v, t}) => (
	<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', padding: '0 220px'}}>
		<Img src={staticFile('logo.jpg')} style={{width: 190, height: 190, borderRadius: 99, opacity: rampa(t, 0.1, 0.5), marginBottom: 46}} />
		<div style={{fontFamily: PLAYFAIR, fontWeight: 800, fontSize: 70, color: '#fff', textAlign: 'center', lineHeight: 1.25, opacity: rampa(t, 0.4, 0.6)}}>{v.texto}</div>
		<div style={{fontFamily: INTER, fontWeight: 800, fontSize: 44, color: AMARILLO, marginTop: 50, letterSpacing: 4, opacity: rampa(t, 1.2, 0.6)}}>DICHO Y HECHO · LO QUE DIJERON DE VERDAD</div>
	</AbsoluteFill>
);

// ---------------------------------------------------------------- piezas comunes
const Subtitulo: React.FC<{b: Bloque; t: number}> = ({b, t}) => {
	if (!b.sub.length) return null;
	const total = b.sub.reduce((s, x) => s + x.length, 0) || 1;
	const f = Math.min(t / Math.max(b.vozDur, 0.5), 0.999);
	let acc = 0;
	let i = 0;
	for (; i < b.sub.length; i++) {
		acc += b.sub[i].length / total;
		if (f < acc) break;
	}
	const txt = b.sub[Math.min(i, b.sub.length - 1)];
	return (
		<div style={{position: 'absolute', left: 0, right: 0, bottom: 46, display: 'flex', justifyContent: 'center', padding: '0 160px'}}>
			<div style={{fontFamily: INTER, fontWeight: 700, fontSize: 40, color: '#fff', background: 'rgba(0,0,0,0.55)', padding: '10px 26px', borderRadius: 12, textAlign: 'center', lineHeight: 1.3}}>{txt}</div>
		</div>
	);
};

const Capitulo: React.FC<{texto: string; t: number}> = ({texto, t}) => {
	const e = rampa(t, 0, 0.4) * (1 - rampa(t, 3.0, 0.5));
	if (e <= 0) return null;
	return (
		<div style={{position: 'absolute', top: 70, right: 100, opacity: e, transform: `translateX(${(1 - e) * 60}px)`, display: 'flex', alignItems: 'center', gap: 20}}>
			<div style={{fontFamily: INTER, fontWeight: 800, fontSize: 36, color: FONDO, background: AMARILLO, padding: '10px 28px', borderRadius: 8, letterSpacing: 2}}>{texto.toUpperCase()}</div>
		</div>
	);
};

const Escena: React.FC<{b: Bloque}> = ({b}) => {
	const frame = useCurrentFrame();
	const t = frame / FPS;
	const v = b.v;
	const entra = rampa(t, 0, 0.4);
	const sale = 1 - rampa(t, b.dur - 0.05, 0.3);
	return (
		<AbsoluteFill style={{opacity: Math.min(entra, sale)}}>
			{v.tipo === 'retrato' ? <Retrato v={v} t={t} dur={b.dur} /> : null}
			{v.tipo === 'cita' ? <Cita v={v} t={t} /> : null}
			{v.tipo === 'documento' ? <Documento v={v} t={t} dur={b.dur} /> : null}
			{v.tipo === 'cifra' ? <Cifra v={v} t={t} /> : null}
			{v.tipo === 'linea' ? <Linea v={v} t={t} /> : null}
			{v.tipo === 'vf' ? <VerdaderoFalso v={v} t={t} /> : null}
			{v.tipo === 'cierre' ? <Cierre v={v} t={t} /> : null}
			{b.capitulo ? <Capitulo texto={b.capitulo} t={t} /> : null}
			<Subtitulo b={b} t={t} />
		</AbsoluteFill>
	);
};

export const Documental: React.FC<DatosDocumental> = (d) => {
	const frame = useCurrentFrame();
	const t = frame / FPS;
	const vol = interpolate(t, [0, 2, d.total - 4, d.total], [0, 0.11, 0.11, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
	return (
		<AbsoluteFill style={{background: FONDO}}>
			<Fondo t={t} />
			{d.bloques.map((b, k) => (
				<Sequence key={k} from={Math.round(b.desde * FPS)} durationInFrames={Math.max(Math.round((b.dur + 0.3) * FPS), 1)}>
					<Escena b={b} />
				</Sequence>
			))}
			{d.audios.map((a, k) => (
				<Sequence key={`a${k}`} from={Math.round(a.desde * FPS)}>
					<Audio src={staticFile(a.src)} volume={1} />
				</Sequence>
			))}
			<Audio src={staticFile(d.musica)} volume={vol} loop />
		</AbsoluteFill>
	);
};
