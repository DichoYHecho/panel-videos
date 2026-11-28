import type {DatosOrigen} from './Origen';
import voz from '../public/proto/origen_ojo_v1.json';

// Ejemplo para el Studio: «ojo por ojo» (prototipo aprobado v3) en el formato por escenas (v4, 28 nov 2026).
// Los vídeos de verdad salen de formatos/fichas/*.json con el motor (videos/formatos.py).
export const ORIGEN_OJO: DatosOrigen = {
	expresion: 'Ojo por ojo',
	voz: {archivo: 'proto/origen_ojo_v1.wav', dur: voz.dur, palabras: voz.palabras},
	musica: 'proto/musica_origen.wav',
	gancho: {a: 'no nació para pedir venganza…', b: 'sino para ponerle límite?', tB: 4.2},
	escenas: [
		{
			tipo: 'mapa', t: 6.55, tPin: 10.23, hace: 'Hace casi 4.000 años', tHace: 7.6,
			mapa: {paisId: '368', pais: 'Irak (actual)', lugar: {nombre: 'Babilonia', lon: 44.42, lat: 32.54}, mares: [{nombre: 'Golfo Pérsico', lon: 50.6, lat: 27.3}], vecinos: {'760': 'Siria', '364': 'Irán', '682': 'Arabia Saudí', '400': 'Jordania', '792': 'Turquía'}, bandera: 'iq', margen: 1.7},
			objeto: {icono: 'estela', rotulo: 'Código de Hammurabi', t: 9.0},
		},
		{tipo: 'pictos', t: 11.4, rotulo: 'Ley 196', a: {icono: 'ojo', txt: 'si le sacas un ojo a otro…', t: 11.4, tachar: true}, b: {icono: 'ojo', txt: '…te sacarán un ojo a ti', t: 13.32, tachar: true}},
		{tipo: 'limite', t: 15.4, titulo: 'ni más, |ni menos', a: 'daño', b: 'castigo'},
		{
			tipo: 'linea', t: 19.0,
			hitos: [
				{titulo: 'Hammurabi', sub: 'Babilonia · h. 1754 a. C.', icono: 'estela', t: 19.0},
				{titulo: 'Éxodo', sub: 'la Biblia', icono: 'libro', frase: 'ojo por ojo, diente por diente', t: 20.2},
				{titulo: 'Jesús', sub: 'los Evangelios', icono: 'mejilla', frase: 'pon la otra mejilla', t: 22.45},
			],
		},
	],
	tPregunta: 28.0,
	pregunta: '¿Tú qué crees que es más justo?',
	opciones: ['Ojo por ojo', 'Poner la otra mejilla'],
};
