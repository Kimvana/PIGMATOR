import {
    createInterpolationTraces
    // updateInterpolationPath
} from "./path.js";
import {
    createPlaneTraces,
    createGamutTraces
} from "./planes.js";

function getThemeColour(variable) {

    const element = document.createElement("span");

    element.style.color = `var(${variable})`;
    document.body.appendChild(element);

    const colour = getComputedStyle(element).color;

    element.remove();

    return colour;
}


export function renderRGBViewer(data) {

    const textColour = getThemeColour("--text");
    const mutedColour = getThemeColour("--muted");

    const planeTraces = createPlaneTraces(data.planes);
    const gamutTraces = createGamutTraces(data.gamut_wireframe);

    const pathTraces = createInterpolationTraces(data);

    const waypointTrace = {
        type: "scatter3d",
        mode: "markers",
        name: "Waypoints",

        x: data.waypoint_x,
        y: data.waypoint_y,
        z: data.waypoint_z,

        marker: {
            size: 7,
            color: data.waypoint_colours,
            line: {
                color: "#222222",
                width: 1
            }
        },

        customdata: data.waypoint_colours,

        hovertemplate:
            "R: %{x:.3f}<br>" +
            "G: %{y:.3f}<br>" +
            "B: %{z:.3f}<br>" +
            "Colour: %{customdata}<br>" +
            "<extra>Waypoint</extra>"
    };


    const layout = {

        height: 550,

        margin: {
            l: 0,
            r: 0,
            t: 20,
            b: 0
        },

        showlegend: false,

        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",

        font: {
            color: textColour
        },

        scene: {

            xaxis: {
                title: { text: "R" },
                range: [0, 1],
                color: textColour,
                gridcolor: mutedColour,
                zerolinecolor: mutedColour
            },

            yaxis: {
                title: { text: "G" },
                range: [0, 1],
                color: textColour,
                gridcolor: mutedColour,
                zerolinecolor: mutedColour
            },

            zaxis: {
                title: { text: "B" },
                range: [0, 1],
                color: textColour,
                gridcolor: mutedColour,
                zerolinecolor: mutedColour
            },

            aspectmode: "cube",

            bgcolor: "rgba(0,0,0,0)"
        }
    };


    Plotly.newPlot(
        "colour-space-viewer",
        [
            ...planeTraces,
            ...gamutTraces,
            ...pathTraces,
            waypointTrace
        ],
        layout,
        {
            responsive: true
        }
    );
}


// export function updateRGBViewer(data) {

//     updateInterpolationPath(data);

//     Plotly.restyle(
//         "colour-space-viewer",
//         {
//             x: [data.waypoint_x],
//             y: [data.waypoint_y],
//             z: [data.waypoint_z],
//             "marker.color": [data.waypoint_colours],
//             customdata: [data.waypoint_colours]
//         },
//         [1]
//     );
// }

export function updateRGBViewer(data) {

    const graph = document.getElementById(
        "colour-space-viewer"
    );

    // Preserve existing plane traces.
    const planeTraces = graph.data.slice(0, 3);
    const gamutTraces = createGamutTraces(data.gamut_wireframe);

    // Generate updated interpolation path.
    const pathTraces = createInterpolationTraces(data);

    // Preserve the existing waypoint trace and its styling.
    const oldWaypoint = graph.data[graph.data.length - 1];

    const waypointTrace = {
        ...oldWaypoint,

        x: data.waypoint_x,
        y: data.waypoint_y,
        z: data.waypoint_z,

        marker: {
            ...oldWaypoint.marker,
            color: data.waypoint_colours
        },

        customdata: data.waypoint_colours
    };

    Plotly.react(
        graph,
        [
            ...planeTraces,
            ...gamutTraces,
            ...pathTraces,
            waypointTrace
        ],
        graph.layout
    );
}


// Expose functions to Python through PyScript.

window.renderRGBViewer = renderRGBViewer;
window.updateRGBViewer = updateRGBViewer;
