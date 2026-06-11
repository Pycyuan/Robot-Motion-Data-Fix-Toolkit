import pinocchio as pin

number_of_joints = 0
joint_upper_limit = []
joint_lower_limit = []


def _collect_joint_limits(
    model: pin.Model,
) -> tuple[list[str], list[float], list[float]]:
    """Return actuated joint names and position limits (lower, upper)."""
    names: list[str] = []
    lowers: list[float] = []
    uppers: list[float] = []
    seen: set[str] = set()

    for joint_id in range(1, model.njoints):
        joint = model.joints[joint_id]
        if joint.nq != 1:
            continue

        name = model.names[joint_id]
        if name in seen:
            continue
        seen.add(name)

        q_idx = joint.idx_q
        names.append(name)
        lowers.append(float(model.lowerPositionLimit[q_idx]))
        uppers.append(float(model.upperPositionLimit[q_idx]))

    return names, lowers, uppers


def _update_robot_info(model: pin.Model) -> None:
    """Fill module-level joint info from a pinocchio model."""
    global number_of_joints, joint_upper_limit, joint_lower_limit

    names, lowers, uppers = _collect_joint_limits(model)
    number_of_joints = len(names)
    joint_lower_limit = lowers
    joint_upper_limit = uppers


def get_robot_info_urdf(urdf_path: str) -> pin.Model:
    """Load URDF and update module-level joint info."""
    model = pin.buildModelFromUrdf(urdf_path)
    _update_robot_info(model)
    return model


def get_robot_info_xml(xml_file: str) -> pin.Model:
    """Load MuJoCo XML and update module-level joint info."""
    model = pin.buildModelFromMJCF(xml_file)
    _update_robot_info(model)
    return model


def show_robot_info(robot: pin.Model) -> None:
    """Print joint count and each joint's upper/lower position limits."""
    names, lowers, uppers = _collect_joint_limits(robot)

    name_width = max(len("关节名"), *(len(name) for name in names))
    limit_width = 10

    print(f"number of joints: {len(names)}\n")
    print(
        f"{'joint_order':<{name_width}}  "
        f"{'upper':>{limit_width}}  "
        f"{'lower':>{limit_width}}"
    )
    print("-" * (name_width + 2 * limit_width + 4))

    for name, upper, lower in zip(names, uppers, lowers):
        print(
            f"{name:<{name_width}}  "
            f"{upper:>{limit_width}.6g}  "
            f"{lower:>{limit_width}.6g}"
        )
