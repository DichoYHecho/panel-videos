/**
 * Formato «El origen» (v4, fase 3.4, 28 nov 2026). De dónde viene una expresión o la historia real de una frase.
 * Mismo estándar aprobado (v3): gancho «¿Sabías que…?», mapa con zoom desde el mapamundi y bandera, pictogramas,
 * línea de tiempo con cámara, pregunta 1/2 a pantalla completa y cierre animado. Ahora va POR ESCENAS: cada vídeo
 * elige en su ficha qué piezas usa y en qué orden (regla de variedad). Sin fuentes en pantalla.
 */
import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {AMARILLO, FPS, INTER, ROJO, lerp, pop, rampa, suave} from './base';
import {MapaPro, type DatosMapa} from './mapas';
import {Cierre} from './cierre';
import {Entra, Palabras, type Palabra} from './LoDijo';

export type NombreIcono =
	| 'estela' | 'libro' | 'mejilla' | 'ojo' | 'pergamino' | 'telescopio' | 'tierra' | 'punal' | 'laurel' | 'teatro'
	| 'bombilla' | 'reloj' | 'sol' | 'manos' | 'perro' | 'herradura' | 'cruz' | 'cuadro' | 'carta' | 'dado' | 'balanza';
type Hito = {titulo: string; sub: string; icono: NombreIcono; frase?: string; t: number};
type Picto = {icono: NombreIcono; txt: string; t: number; tachar?: boolean};
export type Escena =
	| {tipo: 'mapa'; t: number; tPin: number; hace: string; tHace: number; mapa: DatosMapa; objeto?: {icono: NombreIcono; rotulo: string; t: number}}
	| {tipo: 'frase'; t: number; rotulo?: string; frase: string; sub?: string; tSub?: number; sello?: {txt: string; t: number}}
	| {tipo: 'pictos'; t: number; rotulo?: string; a: Picto; b: Picto}
	| {tipo: 'limite'; t: number; titulo: string; a: string; b: string}
	| {tipo: 'linea'; t: number; hitos: Hito[]};
export type DatosOrigen = {
	expresion: string;
	voz: {archivo: string; dur: number; palabras: Palabra[]};
	musica: string;
	gancho: {a: string; b: string; tB: number};
	escenas: Escena[];
	tPregunta: number;
	pregunta: string;
	opciones: [string, string];
};

const ANCHO = 1080;
const ALTO = 1920;
const COLA = 2.8; // ~2,5 s de cierre (Comenta, Me gusta, Síguenos) tras la voz
const FONDO = '#0a0a0a';
const B = '#fff';

export const duracionOrigen = (d: DatosOrigen) => Math.round((d.voz.dur + COLA) * FPS);

// ---------------------------------------------------------------- pictogramas (trazo blanco, acento amarillo)
const Estela: React.FC<{alto: number; e: number}> = ({alto, e}) => {
	const lineas = 16;
	return (
		<svg width={alto * 0.48} height={alto} viewBox="0 0 240 500">
			<path d="M30 500 L30 120 Q30 20 120 20 Q210 20 210 120 L210 500 Z" fill="#1c1c1c" stroke="rgba(255,255,255,0.55)" strokeWidth={4} />
			<path d="M55 140 Q55 60 120 60 Q185 60 185 140 Z" fill="none" stroke={AMARILLO} strokeWidth={3} opacity={0.8} />
			{Array.from({length: lineas}, (_, i) => {
				const y = 170 + i * 19;
				const k = rampa(e * lineas, i, 1);
				return <line key={i} x1={55} y1={y} x2={lerp(55, 185 - (i % 3) * 14, k)} y2={y} stroke="rgba(255,255,255,0.55)" strokeWidth={5} strokeDasharray="6 5" />;
			})}
		</svg>
	);
};

const TRAZOS: Record<Exclude<NombreIcono, 'estela'>, React.ReactNode> = {
	libro: (<><path d="M10 22 Q30 14 50 24 Q70 14 90 22 L90 84 Q70 76 50 86 Q30 76 10 84 Z" /><line x1={50} y1={24} x2={50} y2={86} /><path d="M40 44 V60 M32 52 H48" stroke={AMARILLO} /></>),
	mejilla: (<><path d="M30 56 L30 26 Q30 20 35.5 20 Q41 20 41 26 L41 50" /><path d="M41 48 L41 16 Q41 10 46.5 10 Q52 10 52 16 L52 48" /><path d="M52 48 L52 20 Q52 14 57.5 14 Q63 14 63 20 L63 50" /><path d="M63 50 L63 30 Q63 24 68.5 24 Q74 24 74 30 L74 64 Q74 90 50 90 Q34 90 26 76 L14 56 Q11 50 16 47 Q21 44 25 49 L30 56" /><circle cx={52} cy={66} r={5} fill={AMARILLO} stroke="none" /></>),
	ojo: (<><path d="M6 50 Q50 10 94 50 Q50 90 6 50 Z" /><circle cx={50} cy={50} r={14} fill={B} stroke="none" /><circle cx={50} cy={50} r={6} fill={FONDO} stroke="none" /></>),
	pergamino: (<><path d="M22 18 H74 Q82 18 82 26 V78 Q82 86 74 86 H26" /><path d="M22 18 Q14 18 14 26 Q14 34 22 34 H30 V86 Q30 92 24 92 Q18 92 18 86" /><path d="M40 38 H70 M40 50 H70 M40 62 H62" stroke={AMARILLO} /></>),
	telescopio: (<><path d="M14 58 L70 28 L78 42 L22 72 Z" /><path d="M70 28 L84 20 L90 32 L78 42" /><path d="M46 56 L34 90 M50 54 L62 90" /><circle cx={88} cy={12} r={3} fill={AMARILLO} stroke="none" /></>),
	tierra: (<><circle cx={50} cy={50} r={26} /><path d="M24 50 H76 M50 24 Q36 50 50 76 Q64 50 50 24" /><path d="M14 64 Q8 44 22 28" stroke={AMARILLO} /><path d="M16 22 L22 28 L28 22" stroke={AMARILLO} /><path d="M86 36 Q92 56 78 72" stroke={AMARILLO} /><path d="M84 78 L78 72 L72 78" stroke={AMARILLO} /></>),
	punal: (<><path d="M50 8 L58 22 L58 60 L42 60 L42 22 Z" /><path d="M30 60 H70" stroke={AMARILLO} /><path d="M50 60 V84" /><circle cx={50} cy={90} r={5} /></>),
	laurel: (<><path d="M50 88 Q20 74 18 40 M50 88 Q80 74 82 40" />{[0, 1, 2, 3].map((i) => (<React.Fragment key={i}><ellipse cx={22 + i * 2} cy={44 + i * 11} rx={8} ry={4} transform={`rotate(-50 ${22 + i * 2} ${44 + i * 11})`} stroke={AMARILLO} /><ellipse cx={78 - i * 2} cy={44 + i * 11} rx={8} ry={4} transform={`rotate(50 ${78 - i * 2} ${44 + i * 11})`} stroke={AMARILLO} /></React.Fragment>))}</>),
	teatro: (<><path d="M14 20 H52 V48 Q52 72 33 72 Q14 72 14 48 Z" /><path d="M24 36 H30 M38 36 H44 M24 56 Q33 64 42 56" /><path d="M54 34 H88 V58 Q88 82 71 82 Q54 82 54 58" stroke={AMARILLO} /><path d="M62 50 H68 M76 50 H82 M62 72 Q71 64 80 72" stroke={AMARILLO} /></>),
	bombilla: (<><path d="M50 12 Q76 12 76 40 Q76 54 64 64 V74 H36 V64 Q24 54 24 40 Q24 12 50 12 Z" /><path d="M38 82 H62 M42 90 H58" /><path d="M42 48 L50 36 L58 48" stroke={AMARILLO} /></>),
	reloj: (<><circle cx={50} cy={52} r={34} /><path d="M50 52 V30 M50 52 L64 60" stroke={AMARILLO} /><path d="M40 10 H60 M50 10 V18" /></>),
	sol: (<><circle cx={50} cy={50} r={16} stroke={AMARILLO} />{Array.from({length: 8}, (_, i) => { const a = (i * Math.PI) / 4; return <line key={i} x1={50 + Math.cos(a) * 26} y1={50 + Math.sin(a) * 26} x2={50 + Math.cos(a) * 38} y2={50 + Math.sin(a) * 38} />; })}</>),
	manos: (<><path d="M20 70 Q14 52 26 40 L40 30 Q46 26 48 34 L44 48" /><path d="M80 70 Q86 52 74 40 L60 30 Q54 26 52 34 L56 48" /><path d="M16 74 H84 Q80 90 50 90 Q20 90 16 74 Z" /><path d="M50 8 Q44 18 50 22 Q56 18 50 8 Z M36 14 Q32 20 36 23 Q40 20 36 14 Z M64 14 Q60 20 64 23 Q68 20 64 14 Z" stroke={AMARILLO} /></>),
	perro: (<><path d="M20 40 L26 20 L36 32 H54 L64 20 L70 40 Q74 64 56 76 Q46 82 34 76 Q16 64 20 40 Z" /><circle cx={36} cy={46} r={3} fill={B} stroke="none" /><circle cx={54} cy={46} r={3} fill={B} stroke="none" /><path d="M40 60 Q45 64 50 60" /><path d="M78 30 Q86 34 84 44 M84 22 Q96 32 92 48" stroke={AMARILLO} /></>),
	herradura: (<><path d="M28 86 L22 48 Q20 14 50 14 Q80 14 78 48 L72 86" strokeWidth={9} /><path d="M24 40 h6 M22 56 h6 M70 40 h6 M72 56 h6" stroke={AMARILLO} /></>),
	cruz: (<><path d="M50 10 V90 M28 32 H72" strokeWidth={8} /><path d="M20 90 H80" stroke={AMARILLO} /></>),
	cuadro: (<><rect x={14} y={18} width={72} height={64} /><rect x={22} y={26} width={56} height={48} stroke={AMARILLO} /><path d="M28 68 L42 50 L52 60 L60 52 L72 68" /></>),
	carta: (<><rect x={12} y={26} width={76} height={50} rx={3} /><path d="M12 28 L50 56 L88 28" /><circle cx={70} cy={66} r={7} stroke={AMARILLO} /></>),
	dado: (<><rect x={18} y={18} width={64} height={64} rx={12} /><circle cx={34} cy={34} r={5} fill={AMARILLO} stroke="none" /><circle cx={50} cy={50} r={5} fill={AMARILLO} stroke="none" /><circle cx={66} cy={66} r={5} fill={AMARILLO} stroke="none" /></>),
	balanza: (<><path d="M50 14 V84 M30 88 H70 M18 28 H82" /><path d="M18 28 L8 54 H28 Z M82 28 L72 54 H92 Z" stroke={AMARILLO} /></>),
};

export const Icono: React.FC<{tipo: NombreIcono; tam: number; tachar?: number}> = ({tipo, tam, tachar = 0}) => (
	<div style={{position: 'relative', width: tipo === 'estela' ? tam * 0.48 : tam, height: tam}}>
		{tipo === 'estela' ? (
			<Estela alto={tam} e={1} />
		) : (
			<svg width={tam} height={tam} viewBox="0 0 100 100">
				<g fill="none" stroke={B} strokeWidth={4.5} strokeLinecap="round" strokeLinejoin="round">{TRAZOS[tipo]}</g>
			</svg>
		)}
		{tachar > 0 && (
			<svg width={tam} height={tam} viewBox="0 0 100 100" style={{position: 'absolute', left: 0, top: 0}}>
				<line x1={12} y1={88} x2={lerp(12, 88, tachar)} y2={lerp(88, 12, tachar)} stroke={ROJO} strokeWidth={8} strokeLinecap="round" />
			</svg>
		)}
	</div>
);

// ---------------------------------------------------------------- escenas
type P<E> = {d: DatosOrigen; e: E; t: number; fin: number};

const EscenaGancho: React.FC<{d: DatosOrigen; t: number; fin: number}> = ({d, t, fin}) => {
	const punch = t > d.gancho.tB - 0.05 ? 1 + 0.06 * (1 - suave((t - d.gancho.tB + 0.05) / 0.35)) : 1;
	const eExp = pop(t, 0.8, 0.45);
	const largo = d.expresion.length > 16;
	return (
		<AbsoluteFill style={{background: FONDO, alignItems: 'center', justifyContent: 'center'}}>
			<div style={{position: 'absolute', width: 900, height: 900, borderRadius: '50%', background: 'radial-gradient(circle, rgba(245,197,24,0.10), transparent 65%)', transform: `scale(${1 + 0.15 * Math.sin(t * 1.3)})`}} />
			<div style={{width: 940, textAlign: 'center', fontFamily: INTER, letterSpacing: -2, lineHeight: 1.1, transform: `scale(${(1 + 0.04 * (t / fin)) * punch})`}}>
				<div style={{fontSize: 64, fontWeight: 700, color: 'rgba(255,255,255,0.75)', opacity: rampa(t, 0, 0.3)}}>¿Sabías que</div>
				<div style={{fontSize: largo ? 104 : 150, fontWeight: 900, color: AMARILLO, margin: '10px 0 24px', opacity: Math.min(eExp * 1.5, 1), transform: `scale(${0.7 + 0.3 * eExp})`}}>«{d.expresion}»</div>
				<div style={{fontSize: 74, fontWeight: 800, color: B}}>
					<Palabras txt={d.gancho.a} t={t} t0={1.8} paso={0.18} tam={74} />
				</div>
				<div style={{fontSize: 96, fontWeight: 900, marginTop: 20}}>
					<Palabras txt={d.gancho.b} t={t} t0={d.gancho.tB} paso={0.2} tam={96} color={AMARILLO} />
				</div>
			</div>
		</AbsoluteFill>
	);
};

const EscenaMapa: React.FC<P<Extract<Escena, {tipo: 'mapa'}>>> = ({e, t}) => {
	const eHace = pop(t, e.tHace - 0.05, 0.4);
	const o = e.objeto;
	const eObj = o ? suave((t - o.t + 0.1) / 0.7) : 0;
	return (
		<AbsoluteFill style={{background: FONDO}}>
			<div style={{position: 'absolute', top: 170, left: 0, width: ANCHO, textAlign: 'center', opacity: Math.min(eHace * 1.5, 1), transform: `translateY(${40 * (1 - eHace)}px)`}}>
				<span style={{fontFamily: INTER, fontWeight: 900, fontSize: 86, color: AMARILLO, letterSpacing: -2}}>{e.hace}</span>
			</div>
			<div style={{position: 'absolute', top: 320, left: 40}}>
				<MapaPro m={e.mapa} t={t} t0={e.t} tPin={e.tPin} ancho={1000} alto={1000} />
			</div>
			{o && (
				<div style={{position: 'absolute', right: 60, top: lerp(1900, o.icono === 'estela' ? 1110 : 1270, eObj), width: 340, textAlign: 'center', filter: 'drop-shadow(0 10px 30px rgba(0,0,0,0.8))'}}>
					<div style={{display: 'flex', justifyContent: 'center'}}>
						{o.icono === 'estela' ? <Estela alto={400} e={rampa(t, o.t + 0.3, 1.2)} /> : <div style={{background: '#161616', borderRadius: 30, padding: 26, border: '2px solid rgba(255,255,255,0.18)'}}><Icono tipo={o.icono} tam={200} /></div>}
					</div>
					<div style={{marginTop: 12, fontFamily: INTER, fontWeight: 800, fontSize: 36, color: B}}>{o.rotulo}</div>
				</div>
			)}
		</AbsoluteFill>
	);
};

const Rotulo: React.FC<{txt: string; op: number}> = ({txt, op}) => (
	<div style={{position: 'absolute', top: 300, width: ANCHO, textAlign: 'center', opacity: op}}>
		<span style={{fontFamily: INTER, fontWeight: 800, fontSize: 32, letterSpacing: 4, color: '#111', background: B, padding: '10px 24px', borderRadius: 10, textTransform: 'uppercase'}}>{txt}</span>
	</div>
);

/** Una frase grande (la original, la que circula…), con su traducción o matiz debajo y, si hace falta, un sello. */
const EscenaFrase: React.FC<P<Extract<Escena, {tipo: 'frase'}>>> = ({e, t}) => {
	const n = e.frase.length;
	const tam = n > 60 ? 74 : n > 34 ? 90 : 112;
	const eSub = e.sub ? pop(t, (e.tSub ?? e.t + 1.2) - 0.05, 0.4) : 0;
	const s = e.sello;
	const eSello = s ? suave(Math.min(Math.max((t - s.t) / 0.2, 0), 1)) : 0;
	const golpe = s && t > s.t && t < s.t + 0.3 ? Math.sin(t * 90) * 8 * (1 - (t - s.t) / 0.3) : 0;
	return (
		<AbsoluteFill style={{background: FONDO, alignItems: 'center', justifyContent: 'center', transform: `translateX(${golpe}px)`}}>
			{e.rotulo && <Rotulo txt={e.rotulo} op={rampa(t, e.t, 0.4)} />}
			<div style={{width: 940, textAlign: 'center', fontFamily: INTER, fontWeight: 900, fontSize: tam, lineHeight: 1.1, letterSpacing: -2, color: B, position: 'relative'}}>
				«<Palabras txt={e.frase} t={t} t0={e.t} paso={0.11} tam={tam} />»
				{s && eSello > 0 && (
					<svg width={940} height={300} viewBox="0 0 940 300" style={{position: 'absolute', left: 0, top: '50%', marginTop: -150}}>
						<line x1={20} y1={150} x2={lerp(20, 920, rampa(t, s.t, 0.35))} y2={150} stroke={ROJO} strokeWidth={14} strokeLinecap="round" />
					</svg>
				)}
			</div>
			{e.sub && (
				<div style={{marginTop: 50, width: 900, textAlign: 'center', fontFamily: INTER, fontWeight: 700, fontSize: 56, lineHeight: 1.15, color: AMARILLO, opacity: Math.min(eSub * 1.5, 1), transform: `translateY(${30 * (1 - eSub)}px)`}}>{e.sub}</div>
			)}
			{s && (
				<div style={{position: 'absolute', bottom: 330, opacity: eSello, transform: `rotate(-6deg) scale(${lerp(1.8, 1, eSello)})`}}>
					<span style={{display: 'inline-block', border: `8px solid ${ROJO}`, color: ROJO, fontFamily: INTER, fontWeight: 900, fontSize: 64, padding: '10px 34px', borderRadius: 18, letterSpacing: 2, textTransform: 'uppercase'}}>{s.txt}</span>
				</div>
			)}
		</AbsoluteFill>
	);
};

const EscenaPictos: React.FC<P<Extract<Escena, {tipo: 'pictos'}>>> = ({e, t}) => {
	const flecha = rampa(t, e.b.t - 0.4, 0.4);
	const bloque = (p: Picto) => {
		const k = pop(t, p.t - 0.05, 0.4);
		return (
			<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: Math.min(k * 1.5, 1), transform: `scale(${0.7 + 0.3 * k})`}}>
				<Icono tipo={p.icono} tam={300} tachar={p.tachar ? rampa(t, p.t + 0.6, 0.35) : 0} />
				<div style={{marginTop: 18, width: 900, textAlign: 'center', fontFamily: INTER, fontWeight: 800, fontSize: 48, color: B}}>{p.txt}</div>
			</div>
		);
	};
	return (
		<AbsoluteFill style={{background: FONDO, alignItems: 'center', justifyContent: 'center'}}>
			{e.rotulo && <Rotulo txt={e.rotulo} op={rampa(t, e.t, 0.4)} />}
			<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30, marginTop: 60}}>
				{bloque(e.a)}
				<svg width={80} height={110} style={{opacity: flecha}}>
					<line x1={40} y1={0} x2={40} y2={lerp(0, 90, flecha)} stroke={AMARILLO} strokeWidth={8} strokeLinecap="round" />
					<path d="M18 70 L40 100 L62 70" fill="none" stroke={AMARILLO} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" opacity={flecha > 0.9 ? 1 : 0} />
				</svg>
				{bloque(e.b)}
			</div>
		</AbsoluteFill>
	);
};

/** Dos barras: la segunda intenta pasar la línea del límite y se queda en ella. */
const EscenaLimite: React.FC<P<Extract<Escena, {tipo: 'limite'}>>> = ({e, t}) => {
	const eDano = rampa(t, e.t, 0.6);
	const intento = rampa(t, e.t + 0.6, 0.9);
	const alturaMax = 560;
	const castigo = Math.min(intento * 1.25, 1) * alturaMax;
	const choque = castigo >= alturaMax ? Math.max(0, 1 - (t - (e.t + 0.6 + 0.72)) / 0.3) : 0;
	const barra = (h: number, txt: string, color: string, x: number) => (
		<div style={{position: 'absolute', left: x, bottom: 560, width: 230, textAlign: 'center'}}>
			<div style={{height: h, background: color, borderRadius: '18px 18px 0 0'}} />
			<div style={{position: 'absolute', bottom: -70, width: 230, fontFamily: INTER, fontWeight: 800, fontSize: 46, color: B}}>{txt}</div>
		</div>
	);
	const [t1, t2] = e.titulo.split('|');
	return (
		<AbsoluteFill style={{background: FONDO}}>
			<div style={{position: 'absolute', top: 260, width: ANCHO, textAlign: 'center', fontFamily: INTER, fontWeight: 900, fontSize: 78, color: B, letterSpacing: -2, opacity: rampa(t, e.t, 0.4)}}>
				{t1}<span style={{color: AMARILLO}}>{t2 ?? ''}</span>
			</div>
			{barra(alturaMax * eDano, e.a, 'rgba(255,255,255,0.85)', 220)}
			{barra(Math.min(castigo, alturaMax), e.b, ROJO, 630)}
			<svg width={ANCHO} height={ALTO} style={{position: 'absolute', inset: 0}}>
				<line x1={160} y1={ALTO - 560 - alturaMax} x2={lerp(160, 920, eDano)} y2={ALTO - 560 - alturaMax} stroke={AMARILLO} strokeWidth={6} strokeDasharray="18 12" />
				<text x={930} y={ALTO - 560 - alturaMax - 20} fill={AMARILLO} fontFamily={INTER} fontWeight={900} fontSize={40} textAnchor="end" opacity={eDano}>LÍMITE</text>
			</svg>
			<AbsoluteFill style={{background: AMARILLO, opacity: choque * 0.18}} />
		</AbsoluteFill>
	);
};

/** Línea de tiempo horizontal: la cámara viaja de un hito a otro según la narración. */
const EscenaLinea: React.FC<P<Extract<Escena, {tipo: 'linea'}>>> = ({d, e, t}) => {
	const H = e.hitos;
	const PASO = 640;
	const Y = 900;
	let x = 0;
	for (let i = 0; i < H.length; i++) x = lerp(x, i * PASO, suave((t - H[i].t + 0.1) / 0.8));
	return (
		<AbsoluteFill style={{background: FONDO, overflow: 'hidden'}}>
			<div style={{position: 'absolute', left: 0, top: 0, width: ANCHO, height: ALTO, transform: `translateX(${ANCHO / 2 - x}px)`}}>
				<svg width={PASO * H.length + 400} height={ALTO} style={{position: 'absolute', left: -200, top: 0, overflow: 'visible'}}>
					<line x1={0} y1={Y + 55} x2={200 + PASO * (H.length - 1) * Math.min(rampa(t, H[0].t, H[H.length - 1].t - H[0].t + 0.5), 1) + 200} y2={Y + 55} stroke="rgba(255,255,255,0.3)" strokeWidth={6} strokeDasharray="4 16" strokeLinecap="round" />
				</svg>
				{H.map((h, i) => {
					const k = pop(t, h.t - 0.1, 0.45);
					const activo = i === H.length - 1 ? t >= h.t - 0.1 : t >= h.t - 0.1 && t < H[i + 1].t - 0.1;
					const eFrase = h.frase ? pop(t, i === H.length - 1 ? Math.min(h.t + 0.6, d.tPregunta - 1.8) : h.t + 0.6, 0.4) : 0;
					return (
						<div key={i} style={{position: 'absolute', left: i * PASO - 260, top: Y - 260, width: 520, textAlign: 'center', opacity: Math.min(k * 1.5, 1) * (activo ? 1 : 0.2), transform: `scale(${(0.7 + 0.3 * k) * (activo ? 1 : 0.85)})`}}>
							<div style={{height: 300, display: 'flex', alignItems: 'flex-end', justifyContent: 'center'}}>
								<Icono tipo={h.icono} tam={h.icono === 'estela' ? 300 : 220} />
							</div>
							<div style={{marginTop: 60, fontFamily: INTER, fontWeight: 900, fontSize: 56, color: activo ? AMARILLO : B, letterSpacing: -1}}>{h.titulo}</div>
							<div style={{fontFamily: INTER, fontWeight: 600, fontSize: 34, color: 'rgba(255,255,255,0.65)'}}>{h.sub}</div>
							{h.frase && activo && (
								<div style={{marginTop: 34, fontFamily: INTER, fontWeight: 800, fontSize: 52, lineHeight: 1.12, color: B, opacity: Math.min(eFrase * 1.5, 1), transform: `translateY(${30 * (1 - eFrase)}px)`}}>«{h.frase}»</div>
							)}
							<div style={{position: 'absolute', left: 250, top: 305, width: 20, height: 20, borderRadius: 10, background: activo ? AMARILLO : B}} />
						</div>
					);
				})}
			</div>
		</AbsoluteFill>
	);
};

const EscenaPregunta: React.FC<{d: DatosOrigen; t: number}> = ({d, t}) => {
	const T0 = d.tPregunta;
	const tarjeta = (txt: string, n: string, i: number) => {
		const e = pop(t, T0 + 0.5 + i * 0.25, 0.4);
		const brilla = Math.sin((t - T0) * 3.2 + i * Math.PI) > 0.3;
		return (
			<div key={n} style={{display: 'flex', alignItems: 'center', gap: 26, width: 820, padding: '30px 36px', borderRadius: 28, background: '#161616', border: `4px solid ${brilla ? AMARILLO : 'rgba(255,255,255,0.18)'}`, opacity: Math.min(e * 1.5, 1), transform: `translateX(${(i ? 1 : -1) * 120 * (1 - e)}px)`}}>
				<span style={{width: 84, height: 84, flex: 'none', borderRadius: 42, background: AMARILLO, color: '#111', fontFamily: INTER, fontWeight: 900, fontSize: 52, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{n}</span>
				<span style={{fontFamily: INTER, fontWeight: 800, fontSize: 54, color: B, textAlign: 'left'}}>{txt}</span>
			</div>
		);
	};
	return (
		<AbsoluteFill style={{background: FONDO, alignItems: 'center', justifyContent: 'center'}}>
			<div style={{width: 940, textAlign: 'center', fontFamily: INTER, fontWeight: 900, fontSize: 104, lineHeight: 1.08, letterSpacing: -3, color: B, marginBottom: 70}}>
				<Palabras txt={d.pregunta} t={t} t0={T0 - 0.05} paso={0.12} tam={104} />
			</div>
			<div style={{display: 'flex', flexDirection: 'column', gap: 30}}>
				{tarjeta(d.opciones[0], '1', 0)}
				{tarjeta(d.opciones[1], '2', 1)}
			</div>
			<div style={{marginTop: 60, fontFamily: INTER, fontWeight: 700, fontSize: 40, color: 'rgba(255,255,255,0.75)', opacity: rampa(t, T0 + 1.2, 0.4)}}>Escribe 1 o 2 en comentarios</div>
			<Cierre t={t} t0={d.voz.dur - 0.1} />
		</AbsoluteFill>
	);
};

const VISTA: Record<Escena['tipo'], React.FC<P<any>>> = {mapa: EscenaMapa, frase: EscenaFrase, pictos: EscenaPictos, limite: EscenaLimite, linea: EscenaLinea};

/** Efectos de sonido de cada escena (suaves: nunca tapan la voz). */
const sonidos = (e: Escena): {t: number; s: string; v: number}[] => {
	if (e.tipo === 'mapa') return [{t: e.tHace - 0.05, s: 'pop', v: 0.4}, ...(e.objeto ? [{t: e.objeto.t, s: 'pop', v: 0.3}] : [])];
	if (e.tipo === 'frase') return e.sello ? [{t: e.sello.t - 0.03, s: 'golpe', v: 0.8}] : [];
	if (e.tipo === 'pictos') return [{t: e.a.t + 0.55, s: 'golpe', v: 0.45}, {t: e.b.t + 0.45, s: 'golpe', v: 0.45}];
	if (e.tipo === 'limite') return [{t: e.t + 1.3, s: 'golpe', v: 0.6}];
	return [];
};

export const Origen: React.FC<DatosOrigen> = (d) => {
	const frame = useCurrentFrame();
	const t = frame / FPS;
	const fin = d.voz.dur + COLA;
	const salida = rampa(t, fin - 0.3, 0.3);
	const E = d.escenas;
	const sfx = [{t: d.gancho.tB - 0.2, s: 'golpe', v: 0.8}, ...E.flatMap(sonidos), {t: d.tPregunta - 0.25, s: 'whoosh', v: 0.18}];
	const tramos: [number, number, React.ReactNode][] = [[0, E.length ? E[0].t : d.tPregunta, <EscenaGancho d={d} t={t} fin={E.length ? E[0].t : d.tPregunta} />]];
	E.forEach((e, i) => {
		const b = i + 1 < E.length ? E[i + 1].t : d.tPregunta;
		const V = VISTA[e.tipo];
		tramos.push([e.t, b, <V d={d} e={e} t={t} fin={b} />]);
	});
	tramos.push([d.tPregunta, fin + 1, <EscenaPregunta d={d} t={t} />]);
	return (
		<AbsoluteFill style={{background: FONDO}}>
			<AbsoluteFill style={{opacity: 1 - salida}}>
				{tramos.map(([a, b, nodo], i) =>
					t >= a - 0.25 && t < b + 0.35 ? (
						<Entra key={i} t={t} t0={a - 0.25}>
							{nodo}
						</Entra>
					) : null,
				)}
			</AbsoluteFill>
			<Audio src={staticFile(d.voz.archivo)} />
			<Audio src={staticFile(d.musica)} volume={(f) => 0.12 * (1 - rampa(f / FPS, fin - 0.6, 0.6))} />
			{sfx.map((x, i) => (
				<Sequence key={i} from={Math.max(0, Math.round(x.t * FPS))} durationInFrames={45}>
					<Audio src={staticFile(`sfx/${x.s}.wav`)} volume={x.v} />
				</Sequence>
			))}
		</AbsoluteFill>
	);
};
