#!/usr/bin/env python3

import argparse
import os
import subprocess
import sys
from pathlib import Path
import docker

class ParentAndChildPath:
    def __init__(self, path: Path):
        self._parent: Path| None = None
        self._child: Path| None = None
        if not path.exists():
            return 
        self._child = path.absolute()
        if path.is_file():
            self._parent = path.parent.absolute()
            return 
        if path.is_dir():
            self._parent = path.absolute()

    def __eq__(self, other):
        """
        """
        if not isinstance(other, DirAndFile):
            return NotImplemented
        return self._parent == other._parent

    def __hash__(self):
        """
        Calculates the hash value for a MyObject instance.
        The hash is based on the '_parent' attribute.
        """
        return hash((self._parent))

    def __repr__(self):
        """
        Provides a string representation of the object for debugging.
        """
        return f"ParentAndChildPath(_parent={self._parent}, _child='{self._child}'"
    def is_valid(self):
        return self._parent is not None

    def get_parent(self) -> str:
        return str(self._parent)

    def get_child(self) -> str:
        return str(self._child)

def open_neovim(docker_paths: set, nvim_paths: []):
    """
    Open neovim with the specified working directory
    """
    docker_paths_final = set()
    nvim_paths_final = set()
    for docker_paths_i in docker_paths:
        path = ParentAndChildPath(Path(docker_paths_i))
        if not path.is_valid():
            continue
        docker_paths_final.add(path.get_parent())
    if len(nvim_paths) == 0:
        nvim_paths = ["./"]
    for nvim_paths_i in nvim_paths:
        path = ParentAndChildPath(Path(nvim_paths_i))
        if not path.is_valid():
            continue
        docker_paths_final.add(path.get_parent())
        nvim_paths_final.add(path.get_child())

    docker_subprocess_cmd=[
        "docker", "run", "-it", "--rm",
    ]

    for docker_paths_final_i in docker_paths_final:
        docker_subprocess_cmd.append("-v")
        docker_subprocess_cmd.append(f"{docker_paths_final_i}:{docker_paths_final_i}")

    docker_subprocess_cmd.append("portable_neovim:latest")
    docker_subprocess_cmd.append("nvim")
    for nvim_paths_final_i in nvim_paths_final:
        docker_subprocess_cmd.append(nvim_paths_final_i)

    try:
        subprocess.run(docker_subprocess_cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error opening docker: {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print("Error: docker not found in PATH", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(
        description='Open directories in neovim',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # Add arguments
    parser.add_argument(
        '-p', '--path',
        action='append',
        dest='paths',
        default=[],
        help='Path for mounted dirs (can be used multiple times)'
    )
    
    # Parse arguments
    known_args, unknown_args = parser.parse_known_args()
    
    # Convert paths to Path objects and resolve them
    paths_set = {Path(path).resolve() for path in known_args.paths}
    
    open_neovim(paths_set, unknown_args)


if __name__ == '__main__':
    main()
