import React, { useState } from "react";
import { API_URLS } from "../config/api";   // ✅ CORRECTION ICI

export default function UploadVideo() {
    const [file, setFile] = useState(null);
    const [error, setError] = useState(null);
    const [loading, setLoading] = useState(false);
    const [data, setData] = useState(null); // Pour stocker les résultats de détection

    const handleUpload = async (e) => {
        e.preventDefault();
        if (!file) {
            setError("Veuillez sélectionner une vidéo.");
            return;
        }

        setError(null);
        setLoading(true);
        setData(null);

        const formData = new FormData();
        formData.append("file", file);

        try {
            const res = await fetch(`${API_URLS.ingestion}/video/upload`, {
                method: "POST",
                body: formData,
            });

            if (!res.ok) throw new Error("Erreur upload");

            const json = await res.json();

            // Si la détection a fonctionné sur la frame extraite
            if (json.detection) {
                const d = json.detection;
                setData({
                    image_id: d.image_id,
                    damages: d.damages ?? d.detections ?? [],
                    annotated_image_url: d.annotated_image_url ?? d.annotated_image ?? null
                });
            } else {
                setError("Vidéo uploadée, mais pas de détection retournée.");
            }

        } catch (err) {
            console.error(err);
            setError("Erreur lors de l'upload/analyse.");
        }

        setLoading(false);
    };

    /* =========================
       Helpers UI (KPIs)
    ========================= */
    const totalDamages = data?.damages?.length ?? 0;
    const mainType = totalDamages > 0 ? data.damages[0].class : "Aucun";
    const maxConfidence = totalDamages > 0
        ? `${Math.max(...data.damages.map((d) => d.confidence * 100)).toFixed(1)} %`
        : "0 %";

    return (
        <div className="max-w-7xl mx-auto p-6 space-y-8 text-slate-100">
            <h1 className="text-3xl font-bold">Analyse Vidéo (Beta)</h1>

            <form onSubmit={handleUpload} className="flex gap-4 bg-slate-900 p-4 rounded-lg border border-slate-800">
                <input
                    type="file"
                    accept="video/*"
                    onChange={(e) => setFile(e.target.files[0])}
                    className="flex-1 bg-slate-800 p-2 rounded"
                />
                <button
                    type="submit"
                    disabled={loading}
                    className="bg-blue-600 px-6 py-2 rounded font-semibold text-white"
                >
                    {loading ? "Traitement..." : "Analyser la vidéo"}
                </button>
            </form>

            {error && <div className="p-3 bg-red-900/50 border border-red-700 text-red-200 rounded">{error}</div>}

            {data && (
                <>
                    {/* KPI */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="bg-slate-900 border border-slate-800 rounded-lg p-5">
                            <p className="text-sm text-slate-400">Dommages (1ère frame)</p>
                            <p className="text-2xl font-bold text-blue-400 mt-2">{totalDamages}</p>
                        </div>
                        <div className="bg-slate-900 border border-slate-800 rounded-lg p-5">
                            <p className="text-sm text-slate-400">Type principal</p>
                            <p className="text-2xl font-bold text-blue-400 mt-2">{mainType}</p>
                        </div>
                        <div className="bg-slate-900 border border-slate-800 rounded-lg p-5">
                            <p className="text-sm text-slate-400">Confiance max</p>
                            <p className="text-2xl font-bold text-blue-400 mt-2">{maxConfidence}</p>
                        </div>
                    </div>

                    {/* Image + détails */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-6">
                        <div className="bg-slate-900 p-4 rounded-lg border border-slate-800">
                            <p className="text-sm text-slate-400 mb-2">Aperçu analysé (Frame 0)</p>
                            {data.annotated_image_url ? (
                                <img
                                    src={`${API_URLS.detection}${data.annotated_image_url}`}
                                    alt="annotated"
                                    className="rounded w-full"
                                />
                            ) : (
                                <p className="text-slate-400 text-sm">Image annotée non disponible</p>
                            )}
                        </div>

                        <div className="space-y-3">
                            {data.damages.map((d, i) => (
                                <div key={i} className="bg-slate-900 p-4 rounded-lg border border-slate-800">
                                    <p className="font-semibold">{d.class}</p>
                                    <p className="text-xs text-slate-400">
                                        Confiance : {(d.confidence * 100).toFixed(1)} %
                                    </p>
                                    {d.bbox && (
                                        <p className="text-xs text-slate-500">
                                            bbox : [{d.bbox.map((v) => Math.round(v)).join(", ")}]
                                        </p>
                                    )}
                                </div>
                            ))}
                        </div>
                    </div>
                </>
            )}
        </div>
    );
}
