extends Node2D

const CLASSES := [
	"martial_artist",
	"immortal_cultivator",
	"mechanist",
	"nielong",
]

func _ready() -> void:
	var viewport_size := get_viewport_rect().size
	var start_x := 180.0
	var gap_x := 300.0
	var y := viewport_size.y * 0.52

	for i in CLASSES.size():
		var class_name := CLASSES[i]
		var sprite := AnimatedSprite2D.new()
		var frames := SpriteFrames.new()
		frames.add_animation("idle")
		frames.set_animation_speed("idle", 8.0)
		frames.set_animation_loop("idle", true)

		for frame_index in 6:
			var path := "res://assets/characters_v2/%s/idle/idle_%02d.png" % [class_name, frame_index]
			var texture := load(path)
			if texture:
				frames.add_frame("idle", texture)

		sprite.sprite_frames = frames
		sprite.animation = "idle"
		sprite.position = Vector2(start_x + gap_x * i, y)
		sprite.play()
		add_child(sprite)
