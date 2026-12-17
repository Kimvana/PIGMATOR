
export function createInterpolationTraces(data) {

    return data.interpolation_segments.map(segment => {

        const points = segment.points;

        return {
            type: "scatter3d",
            mode: "lines",

            x: points.map(point => point[0]),
            y: points.map(point => point[1]),
            z: points.map(point => point[2]),

            line: {
                color: segment.colour,
                width: segment.width ?? 5
            },

            hoverinfo: "skip",
            showlegend: false
        };
    });
}



// export async function updateInterpolationPath(data) {

//     const graph = document.getElementById(
//         "colour-space-viewer"
//     );

//     // The waypoint trace is always the final trace.
//     const oldPathCount = graph.data.length - 1;

//     if (oldPathCount > 0) {
//         await Plotly.deleteTraces(
//             graph,
//             Array.from(
//                 { length: oldPathCount },
//                 (_, i) => i
//             )
//         );
//     }

//     const newTraces = createInterpolationTraces(data);

//     if (newTraces.length > 0) {
//         await Plotly.addTraces(
//             graph,
//             newTraces,
//             0
//         );
//     }
// }