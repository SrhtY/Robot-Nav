# Stage 3 | Maximum permissible targeting error

Under the assignment’s spherical model, the maximum permissible 3D targeting error is **3.0 mm**.

The 12 mm-diameter ablation sphere has radius 6 mm and is centred on the actual needle tip. The 6 mm-diameter lesion has radius 3 mm and its centre is the intended target. Assume a single placement and full coverage up to the ablation boundary, with no additional margin.

Let d be the Euclidean distance between the actual tip and the lesion centre. Along the line from the tip through the lesion centre, the farthest lesion point is d + 3 mm from the tip. Every other lesion point is at most that far away. The entire lesion is therefore covered exactly when

$$
d + 3\,\mathrm{mm} \le 6\,\mathrm{mm}
\quad\Longleftrightarrow\quad d \le 3\,\mathrm{mm}.
$$

At d = 3 mm the two surfaces touch internally. At d = 3.1 mm the farthest lesion point lies 0.1 mm beyond the ablation boundary.

![Ablation and lesion spheres in the plane through the tip and target](../results/coverage.png)

The left panel shows the limiting case. The right panel shows a 4 mm error, where a crescent of the lesion (shaded red) lies outside the ablation zone.

For Stage 6, compute each trial’s targeting error as the Euclidean norm of the 3D displacement between the simulated tip and the intended target, expressed in the same frame. Count the trial as fully covered when this norm is at most 3.0 mm.
Authors: Serhat Yaylacam, Elisa Goncalves
