"""Predict the home and three inserted configurations in coincident home MRI axes."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
from registration import ROBOT_MARKERS, mri_to_robot
from kinematics import forward, inverse, workspace_limits

TARGETS = np.array([[-10,-50,55], [10,-60,55], [10,-55,40]])
CENTER = np.array([0,-55,55])


def main():
    fig = plt.figure(figsize=(12,9), layout="constrained")
    angle, length = np.meshgrid(np.linspace(0, 2*np.pi, 45), [-108, 35])
    u, v = np.meshgrid(np.linspace(0, 2*np.pi, 31), np.linspace(0,np.pi,19))
    names = ["Home", "T1", "T2", "T3"]
    with (ROOT / "results" / "predictions.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["pose","translation_mm","roll_deg","insertion_mm",
                         *[f"{p}_{d}_mm" for p in ("M1","M2","M3","tip") for d in "xyz"]])
        for i, name in enumerate(names):
            joints = inverse(*TARGETS[i-1]) if i else (0,0,0)
            s, roll, feed = joints
            theta = np.deg2rad(roll)
            c, h = np.cos(theta), np.sin(theta)
            rotation = np.array([[c,-h,0],[h,c,0],[0,0,1]])
            base = np.array([0,0,s])
            markers = ROBOT_MARKERS @ rotation.T + base
            tip = np.array(forward(*joints))
            frame = mri_to_robot(markers)
            np.testing.assert_allclose(frame[:3,:3],rotation.T,atol=1e-12)
            np.testing.assert_allclose(frame[:3,3],-rotation.T @ base,atol=1e-10)
            if i:
                np.testing.assert_allclose(tip,TARGETS[i-1],atol=1e-10,rtol=0)
                assert np.linalg.norm(TARGETS[i-1]-CENTER) <= 30
                for value,(low,high) in zip(joints, workspace_limits().values()):
                    assert low <= value <= high
            writer.writerow([name,*joints,*markers.ravel(),*tip])
            ax = fig.add_subplot(2,2,i+1, projection="3d")
            # Plot scanner z horizontally and y vertically for a side view with depth.
            ax.plot_surface(length+s,15*np.cos(angle),15*np.sin(angle),
                            color="#849ab2",alpha=.25,linewidth=0)
            ax.plot_wireframe(CENTER[2]+30*np.cos(v),30*np.sin(v)*np.cos(u),
                              CENTER[1]+30*np.sin(v)*np.sin(u),color="#46988f",
                              linewidth=.5,alpha=.35,rstride=2,cstride=3)
            ax.scatter(markers[:,2],markers[:,0],markers[:,1],color="#345392",s=20)
            for j,(x,y,z) in enumerate(markers,1):
                ax.text(z,x,y+3,f"M{j}",fontsize=8)
            ax.scatter(TARGETS[:,2],TARGETS[:,0],TARGETS[:,1],color="#79432d",marker="x")
            if i:
                ax.plot([s,tip[2]],[0,tip[0]],[0,tip[1]],color="#cf5427",lw=3)
                ax.scatter(tip[2],tip[0],tip[1],s=80,facecolors="none",edgecolors="#cf5427")
            ax.set(xlabel="MRI z (mm)",ylabel="MRI x (mm)",zlabel="MRI y (mm)",
                   xlim=(-130,95),ylim=(-40,40),zlim=(-90,30),title=name)
            ax.set_box_aspect((225,80,120))
            ax.set_yticks([-30,0,30])
            ax.view_init(elev=15,azim=-72)
            print(name, "joints", np.round(joints,4), "tip",np.round(tip,4))
    fig.suptitle("Phantom targeting | shaft, fixed markers, prostate and lesion centres")
    fig.savefig(ROOT / "results" / "configurations.png",dpi=160)


if __name__ == "__main__":
    main()

# Authors: Serhat Yaylacam, Elisa Goncalves
