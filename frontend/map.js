// The route map: Amazon Location Service draws the background, and MapLibre
// (a free, open-source library) shows it. The map is an extra: if anything goes
// wrong here, the map hides and the rest of the page still works.

const MAPLIBRE = "https://unpkg.com/maplibre-gl@5.24.2/dist/maplibre-gl";
// "integrity" makes the browser refuse the file if anyone has changed it.
const MAPLIBRE_JS_HASH = "sha384-X6kbdejl82fAIaiA17OIV7LfhWyT6rQvwuUjE6h1+vcrMM+DMjVkzy6lgHDrNksF";
const MAPLIBRE_CSS_HASH = "sha384-uTttxo/aOKbdE5RlD/SPzSDoDmNvGlUYPjONi2MN/b7c9HPSvW07OIuyP7uL6jxK";
const MAP_HOST = "https://maps.geo.ap-south-1.amazonaws.com";
const LEVEL_COLOURS = ["#2f7d5f", "#b5a83a", "#e58a00", "#c22a17"]; // same meaning as the strip

let routeMap = null;       // the map on the page now
let mappedResult = null;   // the trip it shows
let libraryLoading = null;

// Load MapLibre only when the first trip is ready, so the form opens fast.
function loadMapLibrary() {
  libraryLoading ??= new Promise((resolve, reject) => {
    const css = document.createElement("link");
    Object.assign(css, { rel: "stylesheet", href: MAPLIBRE + ".css", integrity: MAPLIBRE_CSS_HASH, crossOrigin: "anonymous" });
    const script = document.createElement("script");
    Object.assign(script, { src: MAPLIBRE + ".js", integrity: MAPLIBRE_JS_HASH, crossOrigin: "anonymous" });
    script.onload = resolve;
    script.onerror = () => { libraryLoading = null; reject(new Error("Map library did not load")); };
    document.head.append(css, script);
  });
  return libraryLoading;
}

// Cut the road into pieces, each with the risk level of its nearest 20 km point.
function roadPieces(road, strip) {
  const levelAt = (km) => strip.reduce((a, b) => (Math.abs(b.km - km) < Math.abs(a.km - km) ? b : a)).level;
  const pieces = [];
  for (let i = 1; i < road.length; i += 1) {
    const level = levelAt((road[i - 1][2] + road[i][2]) / 2);
    const last = pieces[pieces.length - 1];
    if (last && last.properties.level === level) {
      last.geometry.coordinates.push(road[i].slice(0, 2));
    } else {
      pieces.push({
        type: "Feature",
        properties: { level },
        geometry: { type: "LineString", coordinates: [road[i - 1].slice(0, 2), road[i].slice(0, 2)] },
      });
    }
  }
  return { type: "FeatureCollection", features: pieces };
}

// The little box that opens when someone taps a dot.
function popupContent(point) {
  const box = make("div", "", "popup");
  box.append(
    make("b", point.place ? placeText(point.place) : words().fromKm(Math.round(point.km), Math.round(point.km))),
    make("span", `${words().reach}: ${hourText(Number(point.eta.slice(0, 2)))}`),
    make("span", `${words().risk}: ${point.level >= 2 ? words()[point.kind][point.level] : words().levels[point.level]}`),
    make("span", `${words().temperature}: ${point.temp} °C`));
  return box;
}

// Draw the road, the dots and the two end markers on a loaded map.
function drawRoute(map, result) {
  const { road, strip } = result;
  map.addSource("road", { type: "geojson", data: roadPieces(road, strip) });
  const colour = ["match", ["get", "level"], 3, LEVEL_COLOURS[3], 2, LEVEL_COLOURS[2], 1, LEVEL_COLOURS[1], LEVEL_COLOURS[0]];
  const shape = { "line-cap": "round", "line-join": "round" };
  map.addLayer({ id: "road-edge", type: "line", source: "road", layout: shape, paint: { "line-color": "#fff", "line-width": 9 } });
  map.addLayer({
    id: "road-risk", type: "line", source: "road", layout: shape,
    paint: { "line-width": 6, "line-color": colour },
  });

  const dots = strip.map((point, index) => ({
    type: "Feature", properties: { index, level: point.level }, geometry: { type: "Point", coordinates: [point.lon, point.lat] },
  }));
  map.addSource("dots", { type: "geojson", data: { type: "FeatureCollection", features: dots } });
  map.addLayer({ id: "dots", type: "circle", source: "dots", paint: { "circle-radius": 4.5, "circle-color": colour, "circle-stroke-width": 1.5, "circle-stroke-color": "#fff" } });
  // An invisible bigger circle, so the dots are easy to tap with a thumb.
  map.addLayer({ id: "dots-touch", type: "circle", source: "dots", paint: { "circle-radius": 16, "circle-opacity": 0 } });
  map.on("click", "dots-touch", (event) => {
    const point = strip[event.features[0].properties.index];
    new maplibregl.Popup({ maxWidth: "16rem" }).setLngLat([point.lon, point.lat]).setDOMContent(popupContent(point)).addTo(map);
  });

  new maplibregl.Marker({ color: "#00523b" }).setLngLat(road[0].slice(0, 2)).addTo(map);
  new maplibregl.Marker({ color: "#861407" }).setLngLat(road[road.length - 1].slice(0, 2)).addTo(map);
}

// Show the map for one trip. Never throws: on any problem the map just hides.
async function showMap(result) {
  if (result === mappedResult) return; // only the language changed
  mappedResult = result;
  const section = $("map-section");
  section.hidden = true;
  if (routeMap) routeMap.remove();
  routeMap = null;
  if (typeof MAP_KEY === "undefined" || !result.road || !result.best) return;

  try {
    // "IND" draws the borders as India officially shows them.
    const address = `${MAP_HOST}/v2/styles/Standard/descriptor?color-scheme=Light&political-view=IND&key=${MAP_KEY}`;
    const [reply] = await Promise.all([fetch(address), loadMapLibrary()]);
    if (!reply.ok) throw new Error("Map style: status " + reply.status);
    const style = await reply.json();
    if (result !== mappedResult) return; // a newer trip was started meanwhile

    section.hidden = false;
    const bounds = new maplibregl.LngLatBounds();
    result.road.forEach((point) => bounds.extend(point.slice(0, 2)));
    const map = new maplibregl.Map({
      container: "map",
      style,
      bounds,
      fitBoundsOptions: { padding: 40 },
      cooperativeGestures: true, // one finger scrolls the page, two fingers move the map
      // The map tiles need our key on every request.
      transformRequest: (url) => (url.startsWith(MAP_HOST) && !url.includes("key=")
        ? { url: url + (url.includes("?") ? "&" : "?") + "key=" + MAP_KEY } : { url }),
    });
    routeMap = map;
    map.addControl(new maplibregl.NavigationControl({ showCompass: false }));
    // "style.load" comes before the background pictures, so the road shows first.
    map.once("style.load", () => drawRoute(map, result));
  } catch (error) {
    console.warn("The map is not available:", error.message);
    section.hidden = true;
  }
}
