/**
 * Miniaturas de los formatos nuevos (28 nov 2026). Cada una sale de los datos de SU vídeo (la misma ficha):
 * - «¿Lo dijo?»: la foto del autor, el principio de la frase que se le atribuye y el sello FALSO.
 * - «Autor contra autor»: las dos caras enfrentadas con el «VS» y el tema.
 * - «El origen»: la expresión grande, su pictograma y el giro de la historia.
 * 1080×1920 (Shorts). Sin fuentes ni créditos (van en la descripción).
 */
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {AMARILLO, INTER, ROJO} from './base';
import {Icono, type NombreIcono} from './Origen';

type Foto = {foto: string; foco: [number, number]};
export type DatosMiniaturaFormato =
	| {tipo: 'lodijo'; autor: string; cita: string; veredicto?: string} & Foto
	| {tipo: 'contra'; tema: string; a: {nombre: string} & Foto; b: {nombre: string} & Foto}
	| {tipo: 'origen'; expresion: string; giro: string; icono: NombreIcono; dato?: string};

const FONDO = '#0a0a0a';
const T: React.CSSProperties = {fontFamily: INTER, letterSpacing: -3, lineHeight: 1.02};

const FotoBN: React.FC<Foto & {style?: React.CSSProperties}> = ({foto, foco, style}) => (
	<Img src={staticFile(foto)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${foco[0] * 100}% ${foco[1] * 100}%`, filter: 'grayscale(1) contrast(1.15) brightness(0.8)', ...style}} />
);

const Marca: React.FC = () => (
	<div style={{position: 'absolute', bottom: 90, width: '100%', textAlign: 'center', ...T, letterSpacing: 2, fontSize: 34, fontWeight: 800, color: 'rgba(255,255,255,0.7)'}}>
		<span style={{color: AMARILLO}}>«</span> DICHO Y HECHO <span style={{color: AMARILLO}}>»</span>
	</div>
);

const LoDijo: React.FC<Extract<DatosMiniaturaFormato, {tipo: 'lodijo'}>> = (d) => {
	const apellido = d.autor.split(' ').slice(-1)[0];
	return (
		<AbsoluteFill style={{background: FONDO}}>
			<FotoBN foto={d.foto} foco={d.foco} />
			<AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.75) 0%, rgba(0,0,0,0.1) 30%, rgba(0,0,0,0.35) 55%, rgba(0,0,0,0.95) 85%)'}} />
			<div style={{position: 'absolute', top: 200, width: '100%', textAlign: 'center', ...T, fontSize: 130, fontWeight: 900, color: '#fff'}}>
				¿Lo dijo <span style={{color: AMARILLO}}>{apellido}</span>?
			</div>
			<div style={{position: 'absolute', top: 1130, left: 80, width: 920, ...T, letterSpacing: -2, fontSize: 82, fontWeight: 800, color: '#fff'}}>
				<span style={{color: AMARILLO}}>«</span>{d.cita}<span style={{color: AMARILLO}}>»</span>
			</div>
			<div style={{position: 'absolute', top: 820, right: 70, transform: 'rotate(-10deg)'}}>
				<span style={{display: 'inline-block', border: `14px solid ${ROJO}`, color: ROJO, background: 'rgba(0,0,0,0.55)', ...T, letterSpacing: 6, fontSize: 150, fontWeight: 900, padding: '6px 40px', borderRadius: 26}}>{d.veredicto ?? 'FALSO'}</span>
			</div>
			<Marca />
		</AbsoluteFill>
	);
};

const Contra: React.FC<Extract<DatosMiniaturaFormato, {tipo: 'contra'}>> = (d) => (
	<AbsoluteFill style={{background: FONDO}}>
		{/* cada foto se encuadra en SU mitad (62 % del alto) y luego se recorta en diagonal */}
		<div style={{position: 'absolute', inset: 0, clipPath: 'polygon(0 0, 100% 0, 100% 38%, 0 62%)'}}>
			<div style={{position: 'absolute', left: 0, top: 0, width: '100%', height: '62%'}}>
				<FotoBN foto={d.a.foto} foco={d.a.foco} />
			</div>
		</div>
		{/* la de abajo empieza más abajo para que la cara no quede bajo la diagonal; el hueco, con la misma foto oscura */}
		<div style={{position: 'absolute', inset: 0, clipPath: 'polygon(0 62%, 100% 38%, 100% 100%, 0 100%)'}}>
			<FotoBN foto={d.b.foto} foco={d.b.foco} style={{filter: 'grayscale(1) brightness(0.25) blur(18px)'}} />
			<div style={{position: 'absolute', left: 0, top: '46%', width: '100%', height: '54%', WebkitMaskImage: 'linear-gradient(180deg, transparent 0%, #000 12%)'}}>
				<FotoBN foto={d.b.foto} foco={d.b.foco} />
			</div>
		</div>
		<AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.7) 0%, transparent 22%, transparent 78%, rgba(0,0,0,0.85) 100%)'}} />
		<svg width={1080} height={1920} style={{position: 'absolute'}}>
			<line x1={0} y1={1920 * 0.62} x2={1080} y2={1920 * 0.38} stroke={AMARILLO} strokeWidth={14} />
		</svg>
		<div style={{position: 'absolute', top: 960 - 140, left: 540 - 140, width: 280, height: 280, borderRadius: 140, background: AMARILLO, display: 'flex', alignItems: 'center', justifyContent: 'center', ...T, fontSize: 150, fontWeight: 900, color: '#111', boxShadow: '0 0 60px rgba(0,0,0,0.7)'}}>VS</div>
		<div style={{position: 'absolute', top: 120, left: 70, ...T, fontSize: 120, fontWeight: 900, color: '#fff', textShadow: '0 6px 30px #000'}}>{d.a.nombre}</div>
		<div style={{position: 'absolute', bottom: 330, right: 70, textAlign: 'right', ...T, fontSize: 120, fontWeight: 900, color: '#fff', textShadow: '0 6px 30px #000'}}>{d.b.nombre}</div>
		<div style={{position: 'absolute', bottom: 190, width: '100%', textAlign: 'center'}}>
			<span style={{background: AMARILLO, color: '#111', ...T, letterSpacing: 4, fontSize: 64, fontWeight: 900, padding: '12px 36px', borderRadius: 14, textTransform: 'uppercase'}}>{d.tema}</span>
		</div>
		<Marca />
	</AbsoluteFill>
);

const Origen: React.FC<Extract<DatosMiniaturaFormato, {tipo: 'origen'}>> = (d) => (
	<AbsoluteFill style={{background: FONDO, alignItems: 'center'}}>
		<div style={{position: 'absolute', top: 380, width: 1000, height: 1000, left: 40, borderRadius: '50%', background: 'radial-gradient(circle, rgba(245,197,24,0.16), transparent 65%)'}} />
		{d.dato && <div style={{position: 'absolute', top: 190, ...T, letterSpacing: 4, fontSize: 52, fontWeight: 800, color: AMARILLO, textTransform: 'uppercase'}}>{d.dato}</div>}
		<div style={{position: 'absolute', top: 330, width: 980, textAlign: 'center', ...T, fontSize: d.expresion.length > 14 ? 130 : 175, fontWeight: 900, color: '#fff'}}>
			<span style={{color: AMARILLO}}>«</span>{d.expresion}<span style={{color: AMARILLO}}>»</span>
		</div>
		<div style={{position: 'absolute', top: 780}}>
			<Icono tipo={d.icono} tam={480} />
		</div>
		<div style={{position: 'absolute', top: 1360, width: 940, textAlign: 'center', ...T, letterSpacing: -2, fontSize: 92, fontWeight: 900, color: AMARILLO}}>{d.giro}</div>
		<Marca />
	</AbsoluteFill>
);

export const MiniaturaFormato: React.FC<DatosMiniaturaFormato> = (d) =>
	d.tipo === 'lodijo' ? <LoDijo {...d} /> : d.tipo === 'contra' ? <Contra {...d} /> : <Origen {...d} />;
