"use client";

import { useSearchParams } from "next/navigation";
import { PlanMap } from "@/components/plan-map";
import {
  cameras,
  concepts,
  flows,
  zones,
  type Camera,
  type ConceptId,
  type ShopConcept,
} from "@/lib/shop";
import type { ViewIndex } from "@/lib/views";

type Props = {
  planMarkup: Record<string, string>;
  views: ViewIndex;
};

export function Viewer({ planMarkup, views }: Props) {
  const params = useSearchParams();

  const concept =
    concepts.find((item) => item.id === params.get("concept")) ?? concepts[0];
  const compare = params.get("compare") === "1";
  const flow = flows.find((item) => item.id === params.get("flow")) ?? null;
  const zoneList = zones.filter((item) => !item.only || item.only === concept.id);
  const zone = zoneList.find((item) => item.id === params.get("zone")) ?? zoneList[0];

  const hasImage = (cameraId: string, conceptId: ConceptId = concept.id) =>
    Boolean(views[conceptId]?.[cameraId]);
  const zoneCameras = zone.cameraIds
    .map((id) => cameras.find((camera) => camera.id === id))
    .filter((camera): camera is Camera => Boolean(camera));
  const requested = zoneCameras.find(
    (camera) => camera.id === params.get("cam"),
  );
  const camera =
    requested ??
    zoneCameras.find((item) => hasImage(item.id)) ??
    zoneCameras[0] ??
    null;

  const camerasWithImage = new Set(
    cameras
      .filter((item) => concepts.some((c) => hasImage(item.id, c.id)))
      .map((item) => item.id),
  );

  const aerialViews = [
    { key: "1", id: "aerial", label: "입구 쪽에서" },
    { key: "left", id: "aerial-left", label: "창가 쪽에서" },
    { key: "right", id: "aerial-right", label: "안내데스크 쪽에서" },
    { key: "back", id: "aerial-back", label: "관리실 쪽에서" },
  ].filter((item) => views[concept.id]?.[item.id]);
  const aerialView = aerialViews.find((item) => item.key === params.get("aerial"));
  const aerialSrc = aerialView ? views[concept.id]?.[aerialView.id] : undefined;
  const showAerial = Boolean(aerialSrc);

  function update(changes: Record<string, string | null>) {
    const next = new URLSearchParams(window.location.search);
    for (const [key, value] of Object.entries(changes)) {
      if (value === null) next.delete(key);
      else next.set(key, value);
    }
    const query = next.toString();
    window.history.replaceState(
      null,
      "",
      query ? `?${query}` : window.location.pathname,
    );
  }

  const shown = compare ? concepts : [concept];

  return (
    <div className="min-h-full bg-paper text-ink">
      <header className="border-b border-line px-5 py-4 md:px-8">
        <div className="mx-auto flex max-w-[1760px] flex-wrap items-end justify-between gap-4">
          <div>
            <p className="text-xs tracking-[0.22em] text-muted uppercase">
              VIP Interior
            </p>
            <nav className="mt-2 mb-2 flex w-fit overflow-hidden rounded-md border border-ink text-sm" aria-label="지사 선택">
              <span aria-current="page" className="bg-ink px-4 py-1.5 text-paper">
                대전지사
              </span>
              <a href="/seoul-plan.html" className="bg-panel px-4 py-1.5">
                서울지사
              </a>
            </nav>
            <h1 className="text-2xl leading-tight font-medium text-balance md:text-3xl">
              TOMATOK VIP LOUNGE 배치안
            </h1>
          </div>
                <div className="flex w-fit overflow-hidden rounded-md border border-ink text-sm" role="group" aria-label="컨셉">
                  {concepts.map((item, index) => (
                    <button
                      key={item.id}
                      type="button"
                      aria-pressed={item.id === concept.id && !compare}
                      onClick={() => update({ concept: item.id, compare: null })}
                      className={`px-4 py-2 ${
                        item.id === concept.id && !compare ? "bg-ink text-paper" : "bg-panel"
                      }`}
                    >
                      컨셉 {index + 1}안
                    </button>
                  ))}
                </div>
        </div>
      </header>

      <main className="mx-auto max-w-[1760px] px-5 py-6 md:px-8">
        <div className="grid items-start gap-8 lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]">
          <section className="min-w-0 lg:sticky lg:top-4" aria-label="평면도">
            {showAerial && aerialSrc ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img
                src={aerialSrc}
                alt="전체 항공뷰"
                className="block w-full rounded-md border border-line bg-white"
              />
            ) : null}
            {showAerial ? (
              <div className="mt-2 flex flex-wrap gap-2 text-sm">
                {aerialViews.map((item) => (
                  <button
                    key={item.key}
                    type="button"
                    aria-pressed={aerialView?.key === item.key}
                    onClick={() => update({ aerial: item.key })}
                    className={`rounded-md border px-3 py-1.5 ${
                      aerialView?.key === item.key ? "border-ink bg-ink text-paper" : "border-line bg-panel"
                    }`}
                  >
                    {item.label}
                  </button>
                ))}
              </div>
            ) : null}
            <div className={showAerial ? "hidden" : ""}>
            <PlanMap
              markup={planMarkup[concept.id] ?? ""}
              conceptId={concept.id}
              zoneId={zone.id}
              cameraId={camera?.id ?? null}
              camerasWithImage={camerasWithImage}
              flow={flow}
              onSelectZone={(id) => update({ zone: id, cam: null })}
              onSelectCamera={(id) => {
                const target = cameras.find((item) => item.id === id);
                if (target) update({ zone: target.zoneId, cam: id });
              }}
            />
            </div>
            <div className="mt-3 flex flex-wrap items-center gap-2 text-sm">
              <button
                type="button"
                aria-pressed={showAerial}
                onClick={() => update({ aerial: showAerial ? null : "1" })}
                className={`rounded-md border px-3 py-1.5 font-medium ${
                  showAerial ? "border-ink bg-ink text-paper" : "border-ink bg-panel"
                }`}
              >
                {showAerial ? "도면으로 돌아가기" : "전체 항공뷰 보기"}
              </button>
              <a
                href="/tomatok-3d.html"
                target="_blank"
                rel="noreferrer"
                className="rounded-md border border-ink bg-panel px-3 py-1.5 font-medium"
              >
                3D 도면 보기
              </a>
              <a
                href="/download/sign-list.xlsx"
                download="토마톡_사인_제작목록.xlsx"
                className="rounded-md border border-ink bg-panel px-3 py-1.5 font-medium"
              >
                사인 제작 목록 받기 (엑셀)
              </a>
              <span className="ml-2 text-muted">동선 표시</span>
              {flows.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  aria-pressed={flow?.id === item.id}
                  onClick={() =>
                    update({ flow: flow?.id === item.id ? null : item.id })
                  }
                  className="flex items-center gap-2 rounded-md border px-3 py-1.5"
                  style={
                    flow?.id === item.id
                      ? {
                          borderColor: item.color,
                          background: item.color,
                          color: "#fff",
                        }
                      : {
                          borderColor: "var(--line)",
                          background: "var(--panel)",
                        }
                  }
                >
                  <span
                    className="h-2 w-2 rounded-sm"
                    style={{
                      background: flow?.id === item.id ? "#fff" : item.color,
                    }}
                  />
                  {item.label}
                </button>
              ))}
            </div>
            {flow ? (
              <div className="mt-3 text-sm leading-6">
                <ol className="flex flex-wrap gap-x-3 gap-y-1">
                  {flow.stops.map((stop, index) => (
                    <li key={stop.label} className="flex items-center gap-1.5">
                      <span
                        className="grid h-5 w-5 place-items-center rounded-sm text-xs text-white"
                        style={{ background: flow.color }}
                      >
                        {index + 1}
                      </span>
                      {stop.label}
                    </li>
                  ))}
                </ol>
              </div>
            ) : null}
          </section>

          <section
            className="min-w-0 border-t border-line pt-8"
            aria-label="선택한 구역"
            aria-live="polite"
          >
            <div className="grid gap-y-6">
              <div className="min-w-0">
                <p className="text-sm text-muted">{zone.where}</p>
                <h2 className="text-2xl font-medium">{zone.name}</h2>
                <p className="mt-1 text-sm">{zone.size}</p>

                {zoneCameras.length > 1 ? (
                  <div className="mt-3 flex flex-wrap gap-2 text-sm">
                    {zoneCameras.map((item) => (
                      <button
                        key={item.id}
                        type="button"
                        aria-pressed={item.id === camera?.id}
                        onClick={() => update({ cam: item.id })}
                        className={`rounded-full border px-3 py-1 ${
                          item.id === camera?.id
                            ? "border-ink bg-ink text-paper"
                            : "border-line bg-panel"
                        }`}
                      >
                        {item.no}. {item.label}
                        {hasImage(item.id) ? "" : " · 이미지 없음"}
                      </button>
                    ))}
                  </div>
                ) : null}

                <div
                  className={`mt-3 grid gap-3 ${compare ? "sm:grid-cols-2" : ""}`}
                >
                  {shown.map((item) => (
                    <Shot
                      key={item.id}
                      concept={item}
                      camera={camera}
                      src={camera ? views[item.id]?.[camera.id] : undefined}
                      zoneName={zone.name}
                      showConcept={compare}
                    />
                  ))}
                </div>
              </div>
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}

function Shot({
  concept,
  camera,
  src,
  zoneName,
  showConcept,
}: {
  concept: ShopConcept;
  camera: Camera | null;
  src: string | undefined;
  zoneName: string;
  showConcept: boolean;
}) {
  return (
    <figure className="min-w-0">
      <div className="overflow-hidden rounded-md border border-line bg-panel">
        {src && camera ? (
          <a href={src} target="_blank" rel="noopener" title="크게 보기">
            {/* 사람이 넣은 파일을 그대로 보여 준다. 폴더에 넣고 새로고침하면 바로 보여야 해서 최적화를 거치지 않는다. */}
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={src}
              alt={`${concept.label} ${camera.label} 시점`}
              className="block h-auto w-full"
            />
          </a>
        ) : (
          <div className="grid aspect-[3/2] place-items-center px-6 text-center text-sm leading-6 text-muted">
            {camera ? (
              <p>
                「{camera.label}」 시점 이미지는 실제 도면 기준으로 아직 뽑지 않았습니다.
                <br />
                <code className="text-xs">
                  public/views/{concept.id}/{camera.id}.webp
                </code>
                에 넣으면 여기에 보입니다.
              </p>
            ) : (
              <p>{zoneName}은 시점 이미지를 만들지 않는 구역입니다.</p>
            )}
          </div>
        )}
      </div>
      {camera ? (
        <figcaption className="mt-1.5 text-sm text-muted">
          {showConcept ? `${concept.label} · ` : ""}
          카메라 {camera.no} · {camera.label}
        </figcaption>
      ) : null}
    </figure>
  );
}
