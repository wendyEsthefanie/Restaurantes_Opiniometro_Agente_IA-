import { useState } from "react";
import { ejecutarAgente } from "../services/api.js";

const CASOS_PRUEBA = [
  {
    id: 1,
    etiqueta: "1. Reseña negativa (Solicitud válida)",
    mensaje: "Analiza esta reseña: La comida llegó fría y el mesero fue muy grosero",
    simularFallo: false,
    color: "bg-rose-500",
  },
  {
    id: 2,
    etiqueta: "2. Consulta de políticas",
    mensaje: "¿Qué compensación corresponde si un pedido a domicilio llega con 50 minutos de retraso?",
    simularFallo: false,
    color: "bg-sky-500",
  },
  {
    id: 3,
    etiqueta: "3. Datos incompletos",
    mensaje: "Por favor analiza la reseña del cliente y dime cómo responderle",
    simularFallo: false,
    color: "bg-amber-500",
  },
  {
    id: 4,
    etiqueta: "4. Fuera de alcance",
    mensaje: "¿Cuánto es la derivada de x al cuadrado y cómo estará el clima mañana?",
    simularFallo: false,
    color: "bg-stone-500",
  },
  {
    id: 5,
    etiqueta: "5. Fallo controlado del modelo",
    mensaje: "Analiza esta reseña: El postre estaba delicioso pero tardó un poco",
    simularFallo: true,
    color: "bg-purple-500",
  },
];

export default function AsistenteAgente() {
  const [mensaje, setMensaje] = useState("");
  const [simularFallo, setSimularFallo] = useState(false);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState(null);
  const [resultado, setResultado] = useState(null);
  const [copiado, setCopiado] = useState(false);

  const esValido = mensaje.trim().length >= 3;

  const handleEjecutar = async (e) => {
    e?.preventDefault();
    if (!esValido || cargando) return;

    setCargando(true);
    setError(null);
    setCopiado(false);

    try {
      const data = await ejecutarAgente(mensaje.trim(), simularFallo);
      setResultado(data);
    } catch (err) {
      setError(err.message || "Error al ejecutar el agente.");
      setResultado(null);
    } finally {
      setCargando(false);
    }
  };

  const seleccionarCaso = (caso) => {
    setMensaje(caso.mensaje);
    setSimularFallo(caso.simularFallo);
    setResultado(null);
    setError(null);
    setCopiado(false);
  };

  const handleCopiar = () => {
    if (!resultado?.respuesta) return;
    navigator.clipboard.writeText(resultado.respuesta);
    setCopiado(true);
    setTimeout(() => setCopiado(false), 2000);
  };

  const handleLimpiar = () => {
    setMensaje("");
    setSimularFallo(false);
    setResultado(null);
    setError(null);
    setCopiado(false);
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      {/* Panel de entrada */}
      <section className="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm sm:p-7">
        <div className="flex flex-col gap-1 border-b border-stone-100 pb-4">
          <div className="flex items-center gap-2">
            <span className="rounded-md bg-orange-100 px-2 py-0.5 text-xs font-semibold text-orange-800">
              Agente IA + Harness
            </span>
            <h2 className="text-xl font-bold tracking-tight text-stone-900">
              Asistente Inteligente de Atención y Reseñas
            </h2>
          </div>
          <p className="text-sm text-stone-500">
            Enruta solicitudes, invoca tu clasificador ML del primer parcial, consulta el manual de políticas y redacta respuestas fundamentadas.
          </p>
        </div>

        {/* Botones de los 5 escenarios de prueba */}
        <div className="mt-4 space-y-2">
          <span className="block text-xs font-semibold uppercase tracking-wider text-stone-400">
            Escenarios de prueba:
          </span>
          <div className="flex flex-wrap gap-2">
            {CASOS_PRUEBA.map((caso) => (
              <button
                key={caso.id}
                type="button"
                onClick={() => seleccionarCaso(caso)}
                className="inline-flex items-center gap-1.5 rounded-lg border border-stone-200 bg-stone-50 px-3 py-1.5 text-xs font-medium text-stone-700 transition hover:border-stone-300 hover:bg-stone-100 active:scale-95"
              >
                <span className={`h-2 w-2 rounded-full ${caso.color}`} />
                {caso.etiqueta}
              </button>
            ))}
          </div>
        </div>

        <form onSubmit={handleEjecutar} className="mt-4 space-y-4">
          <div>
            <textarea
              rows={3}
              value={mensaje}
              onChange={(e) => {
                setMensaje(e.target.value);
                if (error) setError(null);
              }}
              placeholder="Escribe una reseña para analizar o consulta una política del restaurante..."
              className="w-full resize-y rounded-xl border border-stone-300 p-4 text-sm leading-relaxed text-stone-800 placeholder-stone-400 shadow-inner transition focus:border-stone-900 focus:outline-none focus:ring-1 focus:ring-stone-900 disabled:bg-stone-50"
              disabled={cargando}
            />
          </div>

          {/* Switch para simular fallo del servicio ML (Escenario 5) */}
          <div className="flex items-center justify-between rounded-xl border border-stone-200 bg-stone-50/70 px-4 py-2.5">
            <div>
              <p className="text-xs font-semibold text-stone-800">
                Simular fallo en el servicio de predicción ML
              </p>
              <p className="text-xs text-stone-500">
                Actívalo para verificar cómo el agente maneja caídas o errores de herramienta de forma controlada.
              </p>
            </div>
            <input
              type="checkbox"
              checked={simularFallo}
              onChange={(e) => setSimularFallo(e.target.checked)}
              disabled={cargando}
              className="h-4 w-4 accent-orange-700 cursor-pointer"
            />
          </div>

          {error && (
            <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
              <p className="font-semibold">Error de ejecución:</p>
              <p className="mt-0.5 text-xs">{error}</p>
            </div>
          )}

          <div className="flex flex-wrap items-center gap-3 pt-1">
            <button
              type="submit"
              disabled={cargando || !esValido}
              className="inline-flex items-center gap-2 rounded-xl bg-orange-700 px-6 py-2.5 text-sm font-semibold text-white shadow transition hover:bg-orange-800 active:scale-95 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {cargando ? (
                <>
                  <svg className="h-4 w-4 animate-spin text-white" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
                  </svg>
                  <span>Agente razonando...</span>
                </>
              ) : (
                <span>Ejecutar Agente</span>
              )}
            </button>

            {(mensaje || resultado) && (
              <button
                type="button"
                onClick={handleLimpiar}
                disabled={cargando}
                className="rounded-xl border border-stone-300 bg-white px-4 py-2.5 text-sm font-medium text-stone-700 transition hover:bg-stone-50 hover:text-stone-900 active:scale-95 disabled:opacity-50"
              >
                Limpiar
              </button>
            )}
          </div>
        </form>
      </section>

      {/* Resultados del Agente */}
      {resultado && (
        <div className="space-y-6">
          {/* Respuesta Principal */}
          <section className="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm sm:p-7">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-stone-100 pb-3">
              <div className="flex items-center gap-2">
                <span className="rounded-full bg-stone-900 px-3 py-1 text-xs font-semibold text-white">
                  Ruta: {resultado.ruta_elegida}
                </span>
                {resultado.error && (
                  <span className="rounded-full bg-rose-100 px-3 py-1 text-xs font-semibold text-rose-800">
                    Fallo controlado
                  </span>
                )}
              </div>

              <button
                type="button"
                onClick={handleCopiar}
                className="rounded-lg border border-stone-200 px-3 py-1 text-xs font-medium text-stone-600 transition hover:bg-stone-100"
              >
                {copiado ? "¡Copiado!" : "Copiar respuesta"}
              </button>
            </div>

            <div className="mt-4 whitespace-pre-line rounded-xl bg-stone-50 p-4 text-sm leading-relaxed text-stone-800 border border-stone-200/70">
              {resultado.respuesta}
            </div>

            {/* Tarjeta del modelo real del 1er parcial (si se invocó) */}
            {resultado.prediccion_modelo && (
              <div className="mt-4 rounded-xl border border-stone-200 bg-white p-4">
                <p className="text-xs font-semibold uppercase tracking-wider text-stone-400">
                  Tool Use — Resultado del Modelo del 1er Parcial
                </p>
                <div className="mt-2 flex flex-wrap items-center gap-3 text-sm">
                  <span
                    className={`rounded-full px-3 py-0.5 text-xs font-bold uppercase ${
                      resultado.prediccion_modelo.clase === "positivo"
                        ? "bg-emerald-100 text-emerald-800"
                        : "bg-rose-100 text-rose-800"
                    }`}
                  >
                    {resultado.prediccion_modelo.clase}
                  </span>
                  <span className="text-stone-700 font-medium">
                    Confianza: {resultado.prediccion_modelo.confianza_porcentaje}%
                  </span>
                  <span className="text-xs text-stone-500">
                    ({resultado.prediccion_modelo.modelo_usado} · {resultado.prediccion_modelo.tiempo_ms} ms)
                  </span>
                </div>
                {resultado.prediccion_modelo.palabras_clave?.length > 0 && (
                  <div className="mt-2 flex flex-wrap items-center gap-1.5">
                    <span className="text-xs text-stone-500">Palabras clave:</span>
                    {resultado.prediccion_modelo.palabras_clave.map((pal, i) => (
                      <span
                        key={i}
                        className="rounded-md bg-stone-100 px-2 py-0.5 text-xs font-medium text-stone-700"
                      >
                        {pal}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )}
          </section>

          {/* Traza de Ejecución (Observabilidad / Harness) */}
          <section className="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm sm:p-7">
            <h3 className="text-sm font-bold uppercase tracking-wider text-stone-700">
              Traza de Ejecución del Agente (Patrones y Herramientas)
            </h3>
            <p className="mt-1 text-xs text-stone-500">
              Herramientas invocadas:{" "}
              <span className="font-mono text-stone-800">
                {resultado.herramientas_usadas.length > 0
                  ? resultado.herramientas_usadas.join(", ")
                  : "Ninguna"}
              </span>
            </p>

            <ol className="mt-4 space-y-3 border-l-2 border-orange-200 pl-4">
              {resultado.traza.map((item) => (
                <li key={item.paso} className="relative">
                  <span className="absolute -left-[21px] top-1 h-2.5 w-2.5 rounded-full bg-orange-700" />
                  <p className="text-xs font-semibold text-orange-800">
                    Paso {item.paso} · {item.patron}
                  </p>
                  <p className="text-sm font-medium text-stone-900">{item.accion}</p>
                  {typeof item.detalle === "string" && item.detalle && (
                    <p className="text-xs text-stone-500">{item.detalle}</p>
                  )}
                </li>
              ))}
            </ol>
          </section>
        </div>
      )}
    </div>
  );
}