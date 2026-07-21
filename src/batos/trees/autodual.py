"""Autodual Tree-of-Shapes candidate extraction."""

from dataclasses import dataclass
import warnings

import numpy as np

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    import higra as hg


Candidate = dict[str, int | float]


@dataclass(frozen=True)
class AutodualConfig:
    """Parameters controlling autodual candidate selection."""

    height_factor: float = 0.003
    area_factor: float = 80.0
    area_min: int = 2
    area_max: int = 16_000
    delta_parent_min: int = 0
    dark_percentile_max: float = 99.0

    support_area_min: int = 30
    support_area_max: int = 90_000
    support_max_steps: int = 28
    require_max_support: bool = False
    support_area_ratio_preferred: float = 18.0
    support_area_ratio_width: float = 80.0
    support_contrast_norm: float = 80.0

    delta_norm: float = 20.0
    area_preferred_position: float = 0.42
    area_preferred_width: float = 0.55

    weight_height: float = 0.22
    weight_delta: float = 0.12
    weight_area: float = 0.18
    weight_dark: float = 0.18
    weight_support: float = 0.30

    min_score: float = 0.22
    max_selected_nodes: int = 3_500


@dataclass
class AutodualTreeResult:
    """Result produced by Tree-of-Shapes candidate extraction."""

    tree: object
    candidates: list[Candidate]
    statistics: dict[str, int | float]


def clamp01(value: float) -> float:
    """Clamp a numerical value to the closed interval [0, 1]."""
    return float(max(0.0, min(1.0, value)))


def node_is_min_like(
    node: int,
    parents: np.ndarray,
    altitudes: np.ndarray,
    root: int,
) -> bool:
    """Return whether a node behaves as a dark MIN-like node."""
    if node == root:
        return False

    parent = int(parents[node])

    if parent == node or parent < 0:
        return False

    return int(altitudes[node]) < int(altitudes[parent])


def node_is_max_like(
    node: int,
    parents: np.ndarray,
    altitudes: np.ndarray,
    root: int,
) -> bool:
    """Return whether a node behaves as a bright MAX-like node."""
    if node == root:
        return False

    parent = int(parents[node])

    if parent == node or parent < 0:
        return False

    return int(altitudes[node]) > int(altitudes[parent])


def nearest_max_support(
    node: int,
    parents: np.ndarray,
    altitudes: np.ndarray,
    area: np.ndarray,
    root: int,
    support_area_min: int,
    support_area_max: int,
    max_steps: int,
) -> tuple[int, int]:
    """Find the nearest eligible MAX-like ancestor of a MIN-like node."""
    current = int(parents[node])
    steps = 1
    selected_support = -1

    while current != root and current >= 0 and steps <= max_steps:
        if node_is_max_like(current, parents, altitudes, root):
            current_area = int(area[current])

            if support_area_min <= current_area <= support_area_max:
                selected_support = current
                break

        next_node = int(parents[current])

        if next_node == current:
            break

        current = next_node
        steps += 1

    return selected_support, steps


def build_autodual_candidates(
    image_uint8: np.ndarray,
    config: AutodualConfig,
) -> AutodualTreeResult:
    """Build a 3D Tree of Shapes and select autodual candidate nodes."""
    image_uint8 = np.asarray(image_uint8)

    if image_uint8.ndim != 3:
        raise ValueError(
            f"Expected a three-dimensional volume, got {image_uint8.shape}"
        )

    if image_uint8.dtype != np.uint8:
        raise TypeError(
            f"Expected a uint8 volume, got {image_uint8.dtype}"
        )

    tree, altitudes = hg.component_tree_tree_of_shapes_image3d(image_uint8)

    altitudes = altitudes.astype(np.int64)
    parents = tree.parents().astype(np.int64)
    root = int(tree.root())

    area = hg.attribute_area(tree).astype(np.int64)
    height = hg.attribute_height(tree, altitudes).astype(np.float64)

    min_like_nodes: list[int] = []
    max_like_nodes: list[int] = []

    for node in range(len(parents)):
        if node_is_min_like(node, parents, altitudes, root):
            min_like_nodes.append(node)
        elif node_is_max_like(node, parents, altitudes, root):
            max_like_nodes.append(node)

    min_like = np.asarray(min_like_nodes, dtype=np.int64)
    max_like = np.asarray(max_like_nodes, dtype=np.int64)

    max_min_height = (
        float(np.max(height[min_like]))
        if min_like.size
        else 1.0
    )

    max_max_height = (
        float(np.max(height[max_like]))
        if max_like.size
        else 1.0
    )

    average_min_area = (
        float(np.average(area[min_like]))
        if min_like.size
        else 1.0
    )

    nonzero_values = image_uint8[image_uint8 > 0]

    dark_altitude_max = (
        float(
            np.percentile(
                nonzero_values,
                config.dark_percentile_max,
            )
        )
        if nonzero_values.size
        else 255.0
    )

    candidates: list[Candidate] = []

    for raw_node in min_like:
        node = int(raw_node)
        parent = int(parents[node])

        if parent < 0 or parent == node:
            continue

        node_area = int(area[node])

        if node_area < config.area_min or node_area > config.area_max:
            continue

        if node_area > config.area_factor * average_min_area:
            continue

        if int(altitudes[node]) > dark_altitude_max:
            continue

        delta_parent = (
            int(altitudes[parent])
            - int(altitudes[node])
        )

        if delta_parent < config.delta_parent_min:
            continue

        support, support_steps = nearest_max_support(
            node=node,
            parents=parents,
            altitudes=altitudes,
            area=area,
            root=root,
            support_area_min=config.support_area_min,
            support_area_max=config.support_area_max,
            max_steps=config.support_max_steps,
        )

        has_support = support >= 0

        if config.require_max_support and not has_support:
            continue

        height_score = clamp01(
            float(height[node])
            / max(
                1e-9,
                config.height_factor * max_min_height,
            )
        )

        delta_score = clamp01(
            delta_parent / max(1.0, config.delta_norm)
        )

        log_area = np.log(float(node_area) + 1.0)
        log_min = np.log(float(max(1, config.area_min)) + 1.0)
        log_max = np.log(
            float(max(config.area_min + 1, config.area_max)) + 1.0
        )

        area_position = (
            (log_area - log_min)
            / max(1e-9, log_max - log_min)
        )

        area_score = clamp01(
            1.0
            - abs(
                area_position
                - config.area_preferred_position
            )
            / max(1e-9, config.area_preferred_width)
        )

        dark_score = clamp01(
            (
                dark_altitude_max
                - float(altitudes[node])
            )
            / max(1.0, dark_altitude_max)
        )

        support_score = 0.0
        support_area = 0
        support_height = 0.0
        support_contrast = 0.0

        if has_support:
            support_area = int(area[support])
            support_height = float(height[support])

            support_contrast = abs(
                float(altitudes[support])
                - float(altitudes[node])
            )

            support_height_score = clamp01(
                support_height
                / max(1e-9, 0.10 * max_max_height)
            )

            area_ratio = (
                float(support_area)
                / max(1.0, float(node_area))
            )

            ratio_score = clamp01(
                1.0
                - abs(
                    np.log(area_ratio + 1e-9)
                    - np.log(
                        config.support_area_ratio_preferred
                    )
                )
                / max(
                    1e-9,
                    np.log(config.support_area_ratio_width),
                )
            )

            contrast_score = clamp01(
                support_contrast
                / max(1.0, config.support_contrast_norm)
            )

            depth_score = clamp01(
                1.0
                - (support_steps - 1)
                / max(1.0, config.support_max_steps)
            )

            support_score = (
                0.35 * support_height_score
                + 0.30 * ratio_score
                + 0.25 * contrast_score
                + 0.10 * depth_score
            )

        score = (
            config.weight_height * height_score
            + config.weight_delta * delta_score
            + config.weight_area * area_score
            + config.weight_dark * dark_score
            + config.weight_support * support_score
        )

        if score < config.min_score:
            continue

        candidates.append(
            {
                "node": node,
                "score": score,
                "area": node_area,
                "height": float(height[node]),
                "alt": int(altitudes[node]),
                "parent_alt": int(altitudes[parent]),
                "delta_parent": delta_parent,
                "support": int(support),
                "support_area": int(support_area),
                "support_height": float(support_height),
                "support_contrast": float(support_contrast),
                "support_steps": int(support_steps),
                "h_score": height_score,
                "delta_score": delta_score,
                "area_score": area_score,
                "dark_score": dark_score,
                "support_score": support_score,
            }
        )

    candidates.sort(
        key=lambda candidate: (
            candidate["score"],
            candidate["height"],
            -candidate["area"],
        ),
        reverse=True,
    )

    if config.max_selected_nodes > 0:
        candidates = candidates[: config.max_selected_nodes]

    statistics: dict[str, int | float] = {
        "num_tree_nodes": int(len(parents)),
        "num_min_like_nodes": int(len(min_like)),
        "num_max_like_nodes": int(len(max_like)),
        "num_candidates_after_autodual_scoring": int(
            len(candidates)
        ),
        "max_min_height": float(max_min_height),
        "max_max_height": float(max_max_height),
        "avg_min_like_area": float(average_min_area),
        "dark_alt_max": float(dark_altitude_max),
    }

    return AutodualTreeResult(
        tree=tree,
        candidates=candidates,
        statistics=statistics,
    )
