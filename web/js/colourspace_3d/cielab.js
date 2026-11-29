function getThemeColour(variable) {

    const element = document.createElement("span");

    element.style.color = `var(${variable})`;
    document.body.appendChild(element);

    const colour = getComputedStyle(element).color;

    element.remove();

    return colour;
}


export function renderCIELABViewer(data) {

    const textColour = getThemeColour("--text");
    const mutedColour = getThemeColour("--muted");

    const interpolationTrace = {
        type: "scatter3d",
        mode: "lines",
        name: "Interpolation path",

        x: data.interpolation_x,
        y: data.interpolation_y,
        z: data.interpolation_z,

        line: {
            color: "#777777",
            width: 5
        },

        hovertemplate:
            "L*: %{x:.2f}<br>" +
            "a*: %{y:.2f}<br>" +
            "b*: %{z:.2f}<br>" +
            "<extra>Interpolation path</extra>"
    };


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
            "L*: %{x:.2f}<br>" +
            "a*: %{y:.2f}<br>" +
            "b*: %{z:.2f}<br>" +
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
                title: "L*",
                range: [0, 100],
                color: textColour,
                gridcolor: mutedColour,
                zerolinecolor: mutedColour
            },

            yaxis: {
                title: "a*",
                range: [-100, 100],
                color: textColour,
                gridcolor: mutedColour,
                zerolinecolor: mutedColour
            },

            zaxis: {
                title: "b*",
                range: [-100, 100],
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
            interpolationTrace,
            waypointTrace
        ],
        layout,
        {
            responsive: true
        }
    );
}


export function updateCIELABViewer(data) {

    Plotly.restyle(
        "colour-space-viewer",
        {
            x: [data.interpolation_x],
            y: [data.interpolation_y],
            z: [data.interpolation_z]
        },
        [0]
    );

    Plotly.restyle(
        "colour-space-viewer",
        {
            x: [data.waypoint_x],
            y: [data.waypoint_y],
            z: [data.waypoint_z],
            "marker.color": [data.waypoint_colours],
            customdata: [data.waypoint_colours]
        },
        [1]
    );
}


window.renderCIELABViewer = renderCIELABViewer;
window.updateCIELABViewer = updateCIELABViewer;
