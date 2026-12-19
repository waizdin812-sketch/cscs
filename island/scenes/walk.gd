extends CharacterBody3D

@onready var eye: Camera3D = $Eye

func _ready() -> void:
    Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed("ui_cancel"):
        Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    elif event is InputEventMouseButton and event.pressed:
        Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
    elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        rotate_y(-event.relative.x * 0.0021)
        eye.rotation.x = clampf(eye.rotation.x - event.relative.y * 0.0021, -1.45, 1.45)

func _physics_process(dt: float) -> void:
    var axis := Vector3.ZERO
    if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        axis.x = float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A))
        axis.z = float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W))
    travel_axis(axis, dt)

func travel_axis(axis: Vector3, dt: float) -> void:
    var travel := global_basis * axis.normalized() * 2.25
    velocity.x = move_toward(velocity.x, travel.x, dt * 15.0)
    velocity.z = move_toward(velocity.z, travel.z, dt * 15.0)
    if not is_on_floor():
        velocity.y -= 12.0 * dt
    # Allow the single low porch step while keeping the player out of furniture.
    if is_on_floor() and axis != Vector3.ZERO and test_move(global_transform, travel * dt):
        var raised := global_transform.translated(Vector3.UP * 0.165)
        if not test_move(global_transform, Vector3.UP * 0.165) and not test_move(raised, travel * dt):
            global_position.y += 0.165
    move_and_slide()
