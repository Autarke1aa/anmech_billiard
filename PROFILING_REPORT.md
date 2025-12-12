# Отчет профилирования бильярдной игры

**Дата:** 2025-12-12 20:22:30
**Режим:** Полный запуск игры

---

## ТОП-20 функций по суммарному времени

| № | Функция | Вызовы | Суммарное время (сек) | Время на вызов (мс) |
|---|---------|--------|-----------------------|---------------------|
         192785 function calls (192780 primitive calls) in 11.198 seconds

   Ordered by: cumulative time
   List reduced from 384 to 20 due to restriction <20>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000   11.198   11.198 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:849(run)
        1    0.009    0.009    8.633    8.633 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:375(run)
      597    7.446    0.012    7.446    0.012 {method 'tick' of 'pygame.time.Clock' objects}
        1    0.000    0.000    2.565    2.565 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:208(__init__)
      495    0.007    0.000    2.077    0.004 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:660(_render_frame)
        1    0.006    0.006    1.791    1.791 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:114(choose_theme)
      597    1.249    0.002    1.249    0.002 {built-in method pygame.display.flip}
      495    0.002    0.000    0.681    0.001 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:19(draw_table)
    11024    0.666    0.000    0.666    0.000 {method 'blit' of 'pygame.surface.Surface' objects}
        1    0.380    0.380    0.380    0.380 {built-in method pygame.display.set_mode}
      598    0.308    0.001    0.308    0.001 {built-in method pygame.event.get}
      597    0.306    0.001    0.306    0.001 {method 'fill' of 'pygame.surface.Surface' objects}
      495    0.005    0.000    0.233    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:399(_handle_events)
        1    0.169    0.169    0.178    0.178 {built-in method pygame.base.init}
      495    0.004    0.000    0.171    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:708(_render_cue_and_power)
      229    0.002    0.000    0.155    0.001 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:126(draw_cue)
      495    0.010    0.000    0.131    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:693(_render_balls)
      495    0.002    0.000    0.129    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:500(_update_physics)
        1    0.107    0.107    0.107    0.107 {built-in method pygame.base.quit}
      266    0.015    0.000    0.106    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:514(_update_ball_positions)



---

## ТОП-20 функций по собственному времени

| № | Функция | Вызовы | Собственное время (сек) | Время на вызов (мс) |
|---|---------|--------|-------------------------|---------------------|
         192785 function calls (192780 primitive calls) in 11.198 seconds

   Ordered by: internal time
   List reduced from 384 to 20 due to restriction <20>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
      597    7.446    0.012    7.446    0.012 {method 'tick' of 'pygame.time.Clock' objects}
      597    1.249    0.002    1.249    0.002 {built-in method pygame.display.flip}
    11024    0.666    0.000    0.666    0.000 {method 'blit' of 'pygame.surface.Surface' objects}
        1    0.380    0.380    0.380    0.380 {built-in method pygame.display.set_mode}
      598    0.308    0.001    0.308    0.001 {built-in method pygame.event.get}
      597    0.306    0.001    0.306    0.001 {method 'fill' of 'pygame.surface.Surface' objects}
        1    0.169    0.169    0.178    0.178 {built-in method pygame.base.init}
        1    0.107    0.107    0.107    0.107 {built-in method pygame.base.quit}
        1    0.101    0.101    0.101    0.101 {built-in method pygame.mixer.quit}
      229    0.071    0.000    0.071    0.000 {built-in method pygame.transform.rotate}
       18    0.063    0.003    0.063    0.003 {built-in method pygame.image.load}
     4020    0.061    0.000    0.064    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:95(handle_segment_collisions)
     2617    0.040    0.000    0.040    0.000 {method 'render' of 'pygame.font.Font' objects}
      266    0.017    0.000    0.018    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:157(handle_ball_collisions)
        1    0.016    0.016    0.016    0.016 {built-in method pygame.mixer.init}
      266    0.015    0.000    0.106    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:514(_update_ball_positions)
       18    0.014    0.001    0.014    0.001 {built-in method pygame.transform.smoothscale}
       17    0.012    0.001    0.012    0.001 {method 'convert_alpha' of 'pygame.surface.Surface' objects}
      495    0.010    0.000    0.056    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:805(_render_hud)
      495    0.010    0.000    0.131    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:693(_render_balls)



---

## Анализ по модулям

### Игровая логика

         192785 function calls (192780 primitive calls) in 11.198 seconds

   Ordered by: internal time
   List reduced from 384 to 97 due to restriction <'game'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
      597    7.446    0.012    7.446    0.012 {method 'tick' of 'pygame.time.Clock' objects}
      597    1.249    0.002    1.249    0.002 {built-in method pygame.display.flip}
    11024    0.666    0.000    0.666    0.000 {method 'blit' of 'pygame.surface.Surface' objects}
        1    0.380    0.380    0.380    0.380 {built-in method pygame.display.set_mode}
      598    0.308    0.001    0.308    0.001 {built-in method pygame.event.get}
      597    0.306    0.001    0.306    0.001 {method 'fill' of 'pygame.surface.Surface' objects}
        1    0.169    0.169    0.178    0.178 {built-in method pygame.base.init}
        1    0.107    0.107    0.107    0.107 {built-in method pygame.base.quit}
        1    0.101    0.101    0.101    0.101 {built-in method pygame.mixer.quit}
      229    0.071    0.000    0.071    0.000 {built-in method pygame.transform.rotate}
       18    0.063    0.003    0.063    0.003 {built-in method pygame.image.load}
     4020    0.061    0.000    0.064    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:95(handle_segment_collisions)
     2617    0.040    0.000    0.040    0.000 {method 'render' of 'pygame.font.Font' objects}
      266    0.017    0.000    0.018    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:157(handle_ball_collisions)
        1    0.016    0.016    0.016    0.016 {built-in method pygame.mixer.init}
      266    0.015    0.000    0.106    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:514(_update_ball_positions)
       18    0.014    0.001    0.014    0.001 {built-in method pygame.transform.smoothscale}
       17    0.012    0.001    0.012    0.001 {method 'convert_alpha' of 'pygame.surface.Surface' objects}
      495    0.010    0.000    0.056    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:805(_render_hud)
      495    0.010    0.000    0.131    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:693(_render_balls)
     4020    0.010    0.000    0.011    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:275(is_ball_potted)
        1    0.009    0.009    8.633    8.633 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:375(run)
      495    0.007    0.000    2.077    0.004 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:660(_render_frame)
     7188    0.006    0.000    0.105    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:116(draw_object_ball)
     1881    0.006    0.000    0.006    0.000 {built-in method pygame.draw.rect}
        1    0.006    0.006    1.791    1.791 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:114(choose_theme)
     9044    0.006    0.000    0.006    0.000 {method 'get_rect' of 'pygame.surface.Surface' objects}
     4020    0.005    0.000    0.005    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:59(handle_wall_collision)
      495    0.005    0.000    0.233    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:399(_handle_events)
     4020    0.005    0.000    0.006    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:26(apply_friction)
        1    0.005    0.005    0.005    0.005 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:38(load_sounds)
      495    0.004    0.000    0.171    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:708(_render_cue_and_power)
      495    0.003    0.000    0.003    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:628(_update_achievements_state)
        4    0.003    0.001    0.003    0.001 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:366(font_constructor)
     4020    0.003    0.000    0.003    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:12(update_position)
      229    0.003    0.000    0.011    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:158(draw_power_indicator)
      495    0.002    0.000    0.014    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:79(draw_ball)
      495    0.002    0.000    0.017    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:205(draw_info_button)
        1    0.002    0.002    0.002    0.002 {built-in method pygame.display.set_caption}
      495    0.002    0.000    0.681    0.001 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:19(draw_table)
      229    0.002    0.000    0.155    0.001 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:126(draw_cue)
      495    0.002    0.000    0.019    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:755(_render_info_panel)
      495    0.002    0.000    0.129    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:500(_update_physics)
      266    0.002    0.000    0.020    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:549(_handle_ball_collisions)
        1    0.001    0.001    0.001    0.001 {method 'convert' of 'pygame.surface.Surface' objects}
      732    0.001    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:808(<genexpr>)
      266    0.001    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:551(<listcomp>)
     5867    0.001    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:45(<genexpr>)
      266    0.001    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:585(_check_end_of_shot)
      495    0.001    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:812(<genexpr>)
      495    0.001    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:766(_render_debug_overlays)
      132    0.001    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:561(_on_ball_collision)
      495    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:731(_render_potted_message)
      266    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/rules.py:80(all_balls_stopped)
      110    0.000    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:477(_handle_mousemotion)
        1    0.000    0.000    2.565    2.565 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:208(__init__)
        1    0.000    0.000    0.091    0.091 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:292(_load_images_and_fonts)
      495    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:775(_render_achievements)
       18    0.000    0.000    0.077    0.004 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:74(_load_image_or_exit)
      132    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/rules.py:93(register_first_hit)
       25    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:487(_handle_mousewheel)
       28    0.000    0.000    0.000    0.000 {method 'play' of 'pygame.mixer.Channel' objects}
       13    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:75(play_rail_hit)
        1    0.000    0.000    0.002    0.002 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:152(_font_finder_darwin)
      233    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:434(_handle_mousebuttonup)
      372    0.000    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:124(_parse_font_entry_darwin)
       13    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:98(play_ball_hit)
      233    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:421(_handle_mousebuttondown)
      372    0.000    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:42(_simplename)
      372    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:48(_addfont)
       27    0.000    0.000    0.000    0.000 {method 'get_volume' of 'pygame.mixer.Sound' objects}
       59    0.000    0.000    0.000    0.000 {method 'set_volume' of 'pygame.mixer.Sound' objects}
        1    0.000    0.000    0.005    0.005 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:21(__init__)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/rules.py:45(create_eightball_state)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:61(play_cue_hit)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/rules.py:101(<dictcomp>)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/rules.py:12(_rack_positions)
        5    0.000    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/pkgdata.py:45(getResource)
        4    0.000    0.000    0.006    0.001 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:390(SysFont)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:91(play_pocket)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:271(create_aliases)
        1    0.000    0.000    0.003    0.003 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/freetype.py:1(<module>)
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mouse.get_pos}
        1    0.000    0.000   11.198   11.198 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:849(run)
        2    0.000    0.000    0.000    0.000 {method 'collidepoint' of 'pygame.rect.Rect' objects}
        4    0.000    0.000    0.003    0.001 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:342(initsysfonts)
        1    0.000    0.000    0.003    0.003 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:183(initsysfonts_darwin)
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.pre_init}
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:341(_create_rail_segments)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:260(create_standard_pockets)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/entities.py:65(set_velocity)
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.set_reserved}
        1    0.000    0.000    0.006    0.006 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/macosx.py:8(Video_AutoInit)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/macosx.py:1(<module>)
        3    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/entities.py:31(center_x)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/entities.py:148(<lambda>)
        2    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/entities.py:36(center_y)



### Физика

         192785 function calls (192780 primitive calls) in 11.198 seconds

   Ordered by: internal time
   List reduced from 384 to 8 due to restriction <'physics'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
     4020    0.061    0.000    0.064    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:95(handle_segment_collisions)
      266    0.017    0.000    0.018    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:157(handle_ball_collisions)
     4020    0.010    0.000    0.011    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:275(is_ball_potted)
     4020    0.005    0.000    0.005    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:59(handle_wall_collision)
     4020    0.005    0.000    0.006    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:26(apply_friction)
     4020    0.003    0.000    0.003    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:12(update_position)
      495    0.002    0.000    0.129    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/game.py:500(_update_physics)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/physics.py:260(create_standard_pockets)



### Сущности

         192785 function calls (192780 primitive calls) in 11.198 seconds

   Ordered by: internal time
   List reduced from 384 to 4 due to restriction <'entities'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/entities.py:65(set_velocity)
        3    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/entities.py:31(center_x)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/entities.py:148(<lambda>)
        2    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/entities.py:36(center_y)



### Интерфейс

         192785 function calls (192780 primitive calls) in 11.198 seconds

   Ordered by: internal time
   List reduced from 384 to 81 due to restriction <'ui'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
      597    1.249    0.002    1.249    0.002 {built-in method pygame.display.flip}
        1    0.380    0.380    0.380    0.380 {built-in method pygame.display.set_mode}
      598    0.308    0.001    0.308    0.001 {built-in method pygame.event.get}
        1    0.169    0.169    0.178    0.178 {built-in method pygame.base.init}
        1    0.107    0.107    0.107    0.107 {built-in method pygame.base.quit}
        1    0.101    0.101    0.101    0.101 {built-in method pygame.mixer.quit}
      229    0.071    0.000    0.071    0.000 {built-in method pygame.transform.rotate}
       18    0.063    0.003    0.063    0.003 {built-in method pygame.image.load}
        1    0.016    0.016    0.016    0.016 {built-in method pygame.mixer.init}
       18    0.014    0.001    0.014    0.001 {built-in method pygame.transform.smoothscale}
     7188    0.006    0.000    0.105    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:116(draw_object_ball)
     1881    0.006    0.000    0.006    0.000 {built-in method pygame.draw.rect}
    82911    0.005    0.000    0.005    0.000 {built-in method math.hypot}
        1    0.003    0.003    0.003    0.003 {built-in method _imp.create_dynamic}
      229    0.003    0.000    0.011    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:158(draw_power_indicator)
      495    0.002    0.000    0.014    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:79(draw_ball)
      495    0.002    0.000    0.017    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:205(draw_info_button)
        1    0.002    0.002    0.002    0.002 {built-in method pygame.display.set_caption}
      495    0.002    0.000    0.681    0.001 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:19(draw_table)
      229    0.002    0.000    0.155    0.001 /Users/maloydodon/Documents/Python-project/billiard_game/src/ui.py:126(draw_cue)
      990    0.001    0.000    0.003    0.000 {built-in method builtins.sum}
        2    0.001    0.000    0.001    0.000 {built-in method _posixsubprocess.fork_exec}
        2    0.001    0.000    0.001    0.000 {built-in method posix.read}
     3415    0.001    0.000    0.001    0.000 {built-in method math.exp}
      230    0.000    0.000    0.000    0.000 {built-in method math.cos}
        4    0.000    0.000    0.000    0.000 {built-in method posix.listdir}
      412    0.000    0.000    0.000    0.000 {built-in method builtins.len}
       22    0.000    0.000    0.000    0.000 {built-in method posix.stat}
        8    0.000    0.000    0.000    0.000 {built-in method io.open}
       52    0.000    0.000    0.000    0.000 {built-in method builtins.min}
      230    0.000    0.000    0.000    0.000 {built-in method math.sin}
       73    0.000    0.000    0.000    0.000 {built-in method math.atan2}
      142    0.000    0.000    0.000    0.000 {built-in method math.sqrt}
        3    0.000    0.000    0.000    0.000 {built-in method builtins.print}
     1184    0.000    0.000    0.000    0.000 {built-in method builtins.isinstance}
        2    0.000    0.000    0.000    0.000 {built-in method io.open_code}
        2    0.000    0.000    0.000    0.000 {built-in method posix.open}
     1075    0.000    0.000    0.000    0.000 {built-in method posix.fspath}
        2    0.000    0.000    0.000    0.000 {built-in method marshal.loads}
        5    0.000    0.000    0.000    0.000 {built-in method posix.lstat}
       93    0.000    0.000    0.000    0.000 {built-in method builtins.getattr}
       10    0.000    0.000    0.000    0.000 {built-in method builtins.next}
        4    0.000    0.000    0.000    0.000 {built-in method posix.pipe}
        8    0.000    0.000    0.000    0.000 {built-in method posix.close}
        1    0.000    0.000    0.000    0.000 {built-in method pyexpat.ParserCreate}
        2    0.000    0.000    0.000    0.000 {built-in method posix.uname}
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mouse.get_pos}
        3    0.000    0.000    0.000    0.000 <frozen importlib._bootstrap>:87(acquire)
        4    0.000    0.000    0.000    0.000 {built-in method posix.readlink}
        2    0.000    0.000    0.000    0.000 {built-in method posix.waitpid}
        2    0.000    0.000    0.000    0.000 {built-in method sys.exc_info}
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.pre_init}
        3    0.000    0.000    0.000    0.000 {built-in method builtins.setattr}
        1    0.000    0.000    0.000    0.000 {built-in method _struct.calcsize}
       19    0.000    0.000    0.000    0.000 {built-in method builtins.id}
       11    0.000    0.000    0.000    0.000 {built-in method builtins.hasattr}
        6    0.000    0.000    0.000    0.000 <frozen importlib._bootstrap_external>:79(_unpack_uint32)
        1    0.000    0.000    0.000    0.000 {built-in method sys.exit}
       15    0.000    0.000    0.000    0.000 {built-in method _imp.acquire_lock}
        4    0.000    0.000    0.000    0.000 {built-in method builtins.max}
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.set_reserved}
        2    0.000    0.000    0.003    0.001 {built-in method builtins.exec}
        8    0.000    0.000    0.000    0.000 {built-in method _thread.allocate_lock}
        2    0.000    0.000    0.000    0.000 {built-in method _abc._abc_instancecheck}
        1    0.000    0.000    0.000    0.000 {built-in method _abc._abc_subclasscheck}
       15    0.000    0.000    0.000    0.000 {built-in method _imp.release_lock}
        2    0.000    0.000    0.000    0.000 {built-in method builtins.sorted}
        6    0.000    0.000    0.000    0.000 {built-in method from_bytes}
        3    0.000    0.000    0.000    0.000 {built-in method _imp.is_frozen}
        1    0.000    0.000    0.000    0.000 {built-in method _locale.nl_langinfo}
        7    0.000    0.000    0.000    0.000 {built-in method _thread.get_ident}
        1    0.000    0.000    0.000    0.000 {built-in method _codecs.utf_8_decode}
        5    0.000    0.000    0.000    0.000 {built-in method _stat.S_ISLNK}
        6    0.000    0.000    0.000    0.000 {built-in method _warnings._filters_mutated}
        2    0.000    0.000    0.000    0.000 {built-in method _imp._fix_co_filename}
        2    0.000    0.000    0.000    0.000 {built-in method posix.WIFSTOPPED}
        2    0.000    0.000    0.000    0.000 {built-in method sys.audit}
        1    0.000    0.000    0.000    0.000 {built-in method __new__ of type object at 0x104702860}
        2    0.000    0.000    0.000    0.000 {built-in method posix.waitstatus_to_exitcode}
        1    0.000    0.000    0.000    0.000 {built-in method builtins.any}
        1    0.000    0.000    0.000    0.000 {built-in method _imp.exec_dynamic}



### Правила

         192785 function calls (192780 primitive calls) in 11.198 seconds

   Ordered by: internal time
   List reduced from 384 to 5 due to restriction <'rules'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
      266    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/rules.py:80(all_balls_stopped)
      132    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/rules.py:93(register_first_hit)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/rules.py:45(create_eightball_state)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/rules.py:101(<dictcomp>)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/rules.py:12(_rack_positions)



### Звук

         192785 function calls (192780 primitive calls) in 11.198 seconds

   Ordered by: internal time
   List reduced from 384 to 6 due to restriction <'sound_manager'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.005    0.005    0.005    0.005 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:38(load_sounds)
       13    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:75(play_rail_hit)
       13    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:98(play_ball_hit)
        1    0.000    0.000    0.005    0.005 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:21(__init__)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:61(play_cue_hit)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/billiard_game/src/sound_manager.py:91(play_pocket)



### Библиотека PyGame

         192785 function calls (192780 primitive calls) in 11.198 seconds

   Ordered by: internal time
   List reduced from 384 to 40 due to restriction <'pygame'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
      597    7.446    0.012    7.446    0.012 {method 'tick' of 'pygame.time.Clock' objects}
      597    1.249    0.002    1.249    0.002 {built-in method pygame.display.flip}
    11024    0.666    0.000    0.666    0.000 {method 'blit' of 'pygame.surface.Surface' objects}
        1    0.380    0.380    0.380    0.380 {built-in method pygame.display.set_mode}
      598    0.308    0.001    0.308    0.001 {built-in method pygame.event.get}
      597    0.306    0.001    0.306    0.001 {method 'fill' of 'pygame.surface.Surface' objects}
        1    0.169    0.169    0.178    0.178 {built-in method pygame.base.init}
        1    0.107    0.107    0.107    0.107 {built-in method pygame.base.quit}
        1    0.101    0.101    0.101    0.101 {built-in method pygame.mixer.quit}
      229    0.071    0.000    0.071    0.000 {built-in method pygame.transform.rotate}
       18    0.063    0.003    0.063    0.003 {built-in method pygame.image.load}
     2617    0.040    0.000    0.040    0.000 {method 'render' of 'pygame.font.Font' objects}
        1    0.016    0.016    0.016    0.016 {built-in method pygame.mixer.init}
       18    0.014    0.001    0.014    0.001 {built-in method pygame.transform.smoothscale}
       17    0.012    0.001    0.012    0.001 {method 'convert_alpha' of 'pygame.surface.Surface' objects}
     1881    0.006    0.000    0.006    0.000 {built-in method pygame.draw.rect}
     9044    0.006    0.000    0.006    0.000 {method 'get_rect' of 'pygame.surface.Surface' objects}
        4    0.003    0.001    0.003    0.001 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:366(font_constructor)
        1    0.002    0.002    0.002    0.002 {built-in method pygame.display.set_caption}
        1    0.001    0.001    0.001    0.001 {method 'convert' of 'pygame.surface.Surface' objects}
     5867    0.001    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:45(<genexpr>)
       28    0.000    0.000    0.000    0.000 {method 'play' of 'pygame.mixer.Channel' objects}
        1    0.000    0.000    0.002    0.002 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:152(_font_finder_darwin)
      372    0.000    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:124(_parse_font_entry_darwin)
      372    0.000    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:42(_simplename)
      372    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:48(_addfont)
       27    0.000    0.000    0.000    0.000 {method 'get_volume' of 'pygame.mixer.Sound' objects}
       59    0.000    0.000    0.000    0.000 {method 'set_volume' of 'pygame.mixer.Sound' objects}
        5    0.000    0.000    0.001    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/pkgdata.py:45(getResource)
        4    0.000    0.000    0.006    0.001 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:390(SysFont)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:271(create_aliases)
        1    0.000    0.000    0.003    0.003 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/freetype.py:1(<module>)
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mouse.get_pos}
        2    0.000    0.000    0.000    0.000 {method 'collidepoint' of 'pygame.rect.Rect' objects}
        4    0.000    0.000    0.003    0.001 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:342(initsysfonts)
        1    0.000    0.000    0.003    0.003 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/sysfont.py:183(initsysfonts_darwin)
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.pre_init}
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.set_reserved}
        1    0.000    0.000    0.006    0.006 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/macosx.py:8(Video_AutoInit)
        1    0.000    0.000    0.000    0.000 /Users/maloydodon/Documents/Python-project/virt/lib/python3.9/site-packages/pygame/macosx.py:1(<module>)



