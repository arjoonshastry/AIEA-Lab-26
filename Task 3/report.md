# Task 3 Report — Nautilus
**Goal:** Learn to run code on a GPU cluster so I can do things my laptop can't.


## What Nautilus is
- A big shared supercomputer researchers use over the internet
- Code runs on the cluster's machines, not my laptop's chip.
- Some of those machines have GPUs
- Kubernetes is a job manager that decides whose job runs where and terminates it when finished

## What I did
- Read the Nautilus Guide 2.0, asked in the `#nautilus` Discord channel to be added to the lab's namespace, downloaded my config into `~/.kube/` so `kubectl` could talk to the cluster
- Logged into JupyterHub (`jupyterhub-west.nrp-nautilus.io`) and ran the provided `cifar10_tutorial.ipynb`
  - CIFAR-10 is 60,000 tiny 32×32 images in 10 categories (airplane, cat, dog, ship, etc.)
- Created a PVC (Persistent Volume Claim) `arjoon-task3` at `5Gi`
- Made a Deployment attached to the PVC, uploaded `cifar10train.py`, ran it
- Initially I relied on CPUs instead of GPUs which made the program take way more time to run and multiple failed attempts. The CPU output device was cpu instead of cuda
- Re-ran it as a Job. It was the same training via the YAML template (changed my name and the script path). A Job runs the script and then shuts itself down.
- Deleted the Deployment and Job when they finished.

## How it works
- YAML describing the job → Kubernetes schedules it → container on a GPU machine → results written to my PVC → job exits