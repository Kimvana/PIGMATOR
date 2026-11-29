
import {
    createInterpolationTraces
} from "./path.js";

function getThemeColour(variable) {

    const element = document.createElement("span");

    element.style.color = `var(${variable})`;
    document.body.appendChild(element);

    const colour = getComputedStyle(element).color;

    element.remove();

    return colour;
}


export function renderOKLabViewer(data) {

    const textColour = getThemeColour("--text");
    const mutedColour = getThemeColour("--muted");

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
            "L: %{x:.4f}<br>" +
            "a: %{y:.4f}<br>" +
            "b: %{z:.4f}<br>" +
            "Colour: %{customdata}<br>" +
            "<extra>Waypoint</extra>"
    };


    const layout = {

        height: 600,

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
                title: "L",
                range: [0, 1],
                color: textColour,
                gridcolor: mutedColour,
                zerolinecolor: mutedColour
            },

            yaxis: {
                title: "a",
                range: [-0.5, 0.5],
                color: textColour,
                gridcolor: mutedColour,
                zerolinecolor: mutedColour
            },

            zaxis: {
                title: "b",
                range: [-0.5, 0.5],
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
            ...pathTraces,
            waypointTrace
        ],
        layout,
        {
            responsive: true
        }
    );
}


export function updateOKLabViewer(data) {

    const graph = document.getElementById(
        "colour-space-viewer"
    );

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
            ...pathTraces,
            waypointTrace
        ],
        graph.layout
    );
}


window.renderOKLabViewer = renderOKLabViewer;
window.updateOKLabViewer = updateOKLabViewer;
