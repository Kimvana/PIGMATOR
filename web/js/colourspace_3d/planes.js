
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
