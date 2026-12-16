// Panel «Equipo»: quiénes hicieron PMS. Los nombres viven solo en datos/equipo.json.
import { el } from './util.js';

export function renderEquipo(contenedor, datos) {
  if (!datos) {
    contenedor.replaceChildren(el('p', { class: 'vacio', 'data-prueba': 'equipo-error' }, 'No se pudo cargar la lista del equipo. Cierre el panel y ábralo de nuevo.'));
    return;
  }
  contenedor.replaceChildren(
    el('p', { class: 'equipo-proyecto', 'data-prueba': 'equipo-proyecto' }, `Equipo ${datos.equipo} — ${datos.proyecto}`),
    el('p', { class: 'equipo-institucion', 'data-prueba': 'equipo-institucion' }, `${datos.institucion} — ${datos.programa}`),
    el('h3', { id: 'equipo-subtitulo' }, 'Integrantes'),
    el('ol', { class: 'equipo-lista', 'aria-labelledby': 'equipo-subtitulo', 'data-prueba': 'equipo-integrantes' },
      datos.integrantes.map((nombre) => el('li', {}, nombre))));
}
