
export function createPlaneTraces(
    planes,
    planeNames = ["xy", "xz", "yz"]
) {

    return planeNames.map(name => {

        const plane = planes[name];

        return {
            type: "mesh3d",
            name: `${name.toUpperCase()} plane`,

            x: plane.x,
            y: plane.y,
            z: plane.z,

            i: plane.i,
            j: plane.j,
            k: plane.k,

            vertexcolor: plane.colours,

            opacity: 0.5,

            flatshading: false,

            lighting: {
                ambient: 1,
                diffuse: 0,
                specular: 0,
                roughness: 1,
                fresnel: 0
            },

            hoverinfo: "skip",
            showlegend: false
        };
    });
}


export function updatePlane(traceIndex, plane) {

    const graph = document.getElementById(
        "colour-space-viewer"
    );

    if (!Number.isInteger(traceIndex) || traceIndex < 0) {
        throw new Error(`Invalid plane trace index: ${traceIndex}`);
    }

    Plotly.restyle(
        graph,
        {
            x: [plane.x],
            y: [plane.y],
            z: [plane.z],
            i: [plane.i],
            j: [plane.j],
            k: [plane.k],
            vertexcolor: [plane.colours]
        },
        [traceIndex]
    );
}


// Expose function to Python through PyScript.
window.updatePlane = updatePlane;


function getThemeColour(variable) {

    const element = document.createElement("span");

    element.style.color = `var(${variable})`;
    document.body.appendChild(element);

    const colour = getComputedStyle(element).color;

    element.remove();

    return colour;
}

export function createGamutTraces(wireframe) {

    console.log("Gamut wireframe:", wireframe);
    console.log("First gamut segment:", wireframe?.[0]);
    return wireframe.map(line => ({
        type: "scatter3d",
        mode: "lines",
        name: "sRGB gamut",

        x: line.points.map(p => p[0]),
        y: line.points.map(p => p[1]),
        z: line.points.map(p => p[2]),

        line: {
            color: `rgb(${line.colour.map(
                c => Math.round(c * 255)
            ).join(",")})`,
            width: 1
        },

        hoverinfo: "skip",
        showlegend: false
    }));
}

export function update3DViewerTheme() {

    const graph = document.getElementById(
        "colour-space-viewer"
    );

    // Nothing to update if no 3D viewer is currently displayed.
    if (!graph || !graph.data || !graph.layout.scene) {
        return;
    }

    const textColour = getThemeColour("--text");
    const mutedColour = getThemeColour("--muted");

    Plotly.relayout(
        graph,
        {
            "font.color": textColour,

            "scene.xaxis.color": textColour,
            "scene.yaxis.color": textColour,
            "scene.zaxis.color": textColour,

            "scene.xaxis.gridcolor": mutedColour,
            "scene.yaxis.gridcolor": mutedColour,
            "scene.zaxis.gridcolor": mutedColour,

            "scene.xaxis.zerolinecolor": mutedColour,
            "scene.yaxis.zerolinecolor": mutedColour,
            "scene.zaxis.zerolinecolor": mutedColour,

            "scene.xaxis.title.font.color": textColour,
            "scene.yaxis.title.font.color": textColour,
            "scene.zaxis.title.font.color": textColour
        }
    );
}


// Expose to theme.js
window.update3DViewerTheme = update3DViewerTheme;
