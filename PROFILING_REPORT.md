# Отчет профилирования бильярдной игры

**Дата:** 2025-12-12 19:58:37
**Режим:** Полный запуск игры

---

## ТОП-20 функций по суммарному времени

| № | Функция | Вызовы | Суммарное время (сек) | Время на вызов (мс) |
|---|---------|--------|-----------------------|---------------------|
         514409 function calls (514404 primitive calls) in 24.594 seconds

   Ordered by: cumulative time
   List reduced from 399 to 20 due to restriction <20>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000   24.594   24.594 /Users/kirillp/billiard_game/src/game.py:849(run)
        1    0.031    0.031   22.695   22.695 /Users/kirillp/billiard_game/src/game.py:375(run)
     1377   16.957    0.012   16.957    0.012 {method 'tick' of 'pygame.time.Clock' objects}
     1322    0.018    0.000    5.516    0.004 /Users/kirillp/billiard_game/src/game.py:660(_render_frame)
     1377    3.029    0.002    3.029    0.002 {built-in method pygame.display.flip}
        1    0.001    0.001    1.899    1.899 /Users/kirillp/billiard_game/src/game.py:208(__init__)
     1322    0.005    0.000    1.535    0.001 /Users/kirillp/billiard_game/src/ui.py:19(draw_table)
    27539    1.497    0.000    1.497    0.000 {method 'blit' of 'pygame.surface.Surface' objects}
        1    0.004    0.004    0.974    0.974 /Users/kirillp/billiard_game/src/game.py:114(choose_theme)
     1377    0.758    0.001    0.758    0.001 {method 'fill' of 'pygame.surface.Surface' objects}
     1322    0.004    0.000    0.450    0.000 /Users/kirillp/billiard_game/src/game.py:500(_update_physics)
     1378    0.427    0.000    0.427    0.000 {built-in method pygame.event.get}
     1322    0.008    0.000    0.425    0.000 /Users/kirillp/billiard_game/src/game.py:708(_render_cue_and_power)
     1322    0.023    0.000    0.406    0.000 /Users/kirillp/billiard_game/src/game.py:693(_render_balls)
      418    0.003    0.000    0.398    0.001 /Users/kirillp/billiard_game/src/ui.py:126(draw_cue)
        1    0.384    0.384    0.384    0.384 {built-in method pygame.display.set_mode}
      907    0.052    0.000    0.370    0.000 /Users/kirillp/billiard_game/src/game.py:514(_update_ball_positions)
     1322    0.013    0.000    0.362    0.000 /Users/kirillp/billiard_game/src/game.py:399(_handle_events)
    18551    0.016    0.000    0.340    0.000 /Users/kirillp/billiard_game/src/ui.py:116(draw_object_ball)
    13452    0.211    0.000    0.223    0.000 /Users/kirillp/billiard_game/src/physics.py:95(handle_segment_collisions)



---

## ТОП-20 функций по собственному времени

| № | Функция | Вызовы | Собственное время (сек) | Время на вызов (мс) |
|---|---------|--------|-------------------------|---------------------|
         514409 function calls (514404 primitive calls) in 24.594 seconds

   Ordered by: internal time
   List reduced from 399 to 20 due to restriction <20>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
     1377   16.957    0.012   16.957    0.012 {method 'tick' of 'pygame.time.Clock' objects}
     1377    3.029    0.002    3.029    0.002 {built-in method pygame.display.flip}
    27539    1.497    0.000    1.497    0.000 {method 'blit' of 'pygame.surface.Surface' objects}
     1377    0.758    0.001    0.758    0.001 {method 'fill' of 'pygame.surface.Surface' objects}
     1378    0.427    0.000    0.427    0.000 {built-in method pygame.event.get}
        1    0.384    0.384    0.384    0.384 {built-in method pygame.display.set_mode}
    13452    0.211    0.000    0.223    0.000 /Users/kirillp/billiard_game/src/physics.py:95(handle_segment_collisions)
        1    0.208    0.208    0.219    0.219 {built-in method pygame.base.init}
       18    0.167    0.009    0.167    0.009 {built-in method pygame.image.load}
      418    0.139    0.000    0.139    0.000 {built-in method pygame.transform.rotate}
        1    0.102    0.102    0.102    0.102 {built-in method pygame.base.quit}
        1    0.101    0.101    0.101    0.101 {built-in method pygame.mixer.quit}
     5926    0.077    0.000    0.077    0.000 {method 'render' of 'pygame.font.Font' objects}
      907    0.059    0.000    0.061    0.000 /Users/kirillp/billiard_game/src/physics.py:157(handle_ball_collisions)
      907    0.052    0.000    0.370    0.000 /Users/kirillp/billiard_game/src/game.py:514(_update_ball_positions)
    13452    0.036    0.000    0.042    0.000 /Users/kirillp/billiard_game/src/physics.py:275(is_ball_potted)
        1    0.031    0.031   22.695   22.695 /Users/kirillp/billiard_game/src/game.py:375(run)
     1322    0.024    0.000    0.154    0.000 /Users/kirillp/billiard_game/src/game.py:805(_render_hud)
     1322    0.023    0.000    0.406    0.000 /Users/kirillp/billiard_game/src/game.py:693(_render_balls)
    13452    0.022    0.000    0.022    0.000 /Users/kirillp/billiard_game/src/physics.py:59(handle_wall_collision)



---

## Анализ по модулям

### Игровая логика

         514409 function calls (514404 primitive calls) in 24.594 seconds

   Ordered by: internal time
   List reduced from 399 to 112 due to restriction <'game'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
     1377   16.957    0.012   16.957    0.012 {method 'tick' of 'pygame.time.Clock' objects}
     1377    3.029    0.002    3.029    0.002 {built-in method pygame.display.flip}
    27539    1.497    0.000    1.497    0.000 {method 'blit' of 'pygame.surface.Surface' objects}
     1377    0.758    0.001    0.758    0.001 {method 'fill' of 'pygame.surface.Surface' objects}
     1378    0.427    0.000    0.427    0.000 {built-in method pygame.event.get}
        1    0.384    0.384    0.384    0.384 {built-in method pygame.display.set_mode}
    13452    0.211    0.000    0.223    0.000 /Users/kirillp/billiard_game/src/physics.py:95(handle_segment_collisions)
        1    0.208    0.208    0.219    0.219 {built-in method pygame.base.init}
       18    0.167    0.009    0.167    0.009 {built-in method pygame.image.load}
      418    0.139    0.000    0.139    0.000 {built-in method pygame.transform.rotate}
        1    0.102    0.102    0.102    0.102 {built-in method pygame.base.quit}
        1    0.101    0.101    0.101    0.101 {built-in method pygame.mixer.quit}
     5926    0.077    0.000    0.077    0.000 {method 'render' of 'pygame.font.Font' objects}
      907    0.059    0.000    0.061    0.000 /Users/kirillp/billiard_game/src/physics.py:157(handle_ball_collisions)
      907    0.052    0.000    0.370    0.000 /Users/kirillp/billiard_game/src/game.py:514(_update_ball_positions)
    13452    0.036    0.000    0.042    0.000 /Users/kirillp/billiard_game/src/physics.py:275(is_ball_potted)
        1    0.031    0.031   22.695   22.695 /Users/kirillp/billiard_game/src/game.py:375(run)
     1322    0.024    0.000    0.154    0.000 /Users/kirillp/billiard_game/src/game.py:805(_render_hud)
     1322    0.023    0.000    0.406    0.000 /Users/kirillp/billiard_game/src/game.py:693(_render_balls)
    13452    0.022    0.000    0.022    0.000 /Users/kirillp/billiard_game/src/physics.py:59(handle_wall_collision)
     1322    0.018    0.000    5.516    0.004 /Users/kirillp/billiard_game/src/game.py:660(_render_frame)
       18    0.017    0.001    0.017    0.001 {built-in method pygame.transform.smoothscale}
    18551    0.016    0.000    0.340    0.000 /Users/kirillp/billiard_game/src/ui.py:116(draw_object_ball)
        1    0.015    0.015    0.015    0.015 {built-in method pygame.mixer.init}
     4008    0.015    0.000    0.015    0.000 {built-in method pygame.draw.rect}
    13452    0.014    0.000    0.020    0.000 /Users/kirillp/billiard_game/src/physics.py:26(apply_friction)
       17    0.014    0.001    0.014    0.001 {method 'convert_alpha' of 'pygame.surface.Surface' objects}
     1322    0.013    0.000    0.362    0.000 /Users/kirillp/billiard_game/src/game.py:399(_handle_events)
    22251    0.012    0.000    0.012    0.000 {method 'get_rect' of 'pygame.surface.Surface' objects}
     1322    0.010    0.000    0.010    0.000 /Users/kirillp/billiard_game/src/game.py:628(_update_achievements_state)
    13452    0.010    0.000    0.010    0.000 /Users/kirillp/billiard_game/src/physics.py:12(update_position)
     1322    0.008    0.000    0.425    0.000 /Users/kirillp/billiard_game/src/game.py:708(_render_cue_and_power)
      907    0.006    0.000    0.071    0.000 /Users/kirillp/billiard_game/src/game.py:549(_handle_ball_collisions)
     1322    0.006    0.000    0.049    0.000 /Users/kirillp/billiard_game/src/ui.py:205(draw_info_button)
     1322    0.006    0.000    0.040    0.000 /Users/kirillp/billiard_game/src/ui.py:79(draw_ball)
     1322    0.005    0.000    1.535    0.001 /Users/kirillp/billiard_game/src/ui.py:19(draw_table)
     1322    0.004    0.000    0.450    0.000 /Users/kirillp/billiard_game/src/game.py:500(_update_physics)
     1322    0.004    0.000    0.054    0.000 /Users/kirillp/billiard_game/src/game.py:755(_render_info_panel)
      418    0.004    0.000    0.019    0.000 /Users/kirillp/billiard_game/src/ui.py:158(draw_power_indicator)
      907    0.004    0.000    0.004    0.000 /Users/kirillp/billiard_game/src/game.py:551(<listcomp>)
        1    0.004    0.004    0.974    0.974 /Users/kirillp/billiard_game/src/game.py:114(choose_theme)
        1    0.003    0.003    0.003    0.003 /Users/kirillp/billiard_game/src/sound_manager.py:38(load_sounds)
     2220    0.003    0.000    0.003    0.000 /Users/kirillp/billiard_game/src/game.py:808(<genexpr>)
      418    0.003    0.000    0.398    0.001 /Users/kirillp/billiard_game/src/ui.py:126(draw_cue)
      907    0.003    0.000    0.005    0.000 /Users/kirillp/billiard_game/src/game.py:585(_check_end_of_shot)
      907    0.002    0.000    0.002    0.000 /Users/kirillp/billiard_game/src/rules.py:80(all_balls_stopped)
     1703    0.002    0.000    0.002    0.000 /Users/kirillp/billiard_game/src/game.py:812(<genexpr>)
      260    0.001    0.000    0.002    0.000 /Users/kirillp/billiard_game/src/game.py:477(_handle_mousemotion)
        1    0.001    0.001    0.001    0.001 {built-in method pygame.display.set_caption}
        4    0.001    0.000    0.002    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:366(font_constructor)
     1322    0.001    0.000    0.001    0.000 /Users/kirillp/billiard_game/src/game.py:731(_render_potted_message)
        1    0.001    0.001    0.001    0.001 {method 'convert' of 'pygame.surface.Surface' objects}
     5805    0.001    0.000    0.001    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:45(<genexpr>)
     1322    0.001    0.000    0.001    0.000 /Users/kirillp/billiard_game/src/game.py:766(_render_debug_overlays)
     1322    0.001    0.000    0.001    0.000 /Users/kirillp/billiard_game/src/game.py:775(_render_achievements)
        1    0.001    0.001    1.899    1.899 /Users/kirillp/billiard_game/src/game.py:208(__init__)
        1    0.000    0.000    0.200    0.200 /Users/kirillp/billiard_game/src/game.py:292(_load_images_and_fonts)
       18    0.000    0.000    0.182    0.010 /Users/kirillp/billiard_game/src/game.py:74(_load_image_or_exit)
       47    0.000    0.000    0.000    0.000 {method 'play' of 'pygame.mixer.Channel' objects}
       51    0.000    0.000    0.001    0.000 /Users/kirillp/billiard_game/src/game.py:561(_on_ball_collision)
       43    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/game.py:487(_handle_mousewheel)
       21    0.000    0.000    0.001    0.000 /Users/kirillp/billiard_game/src/sound_manager.py:75(play_rail_hit)
        1    0.000    0.000    0.004    0.004 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:152(_font_finder_darwin)
      368    0.000    0.000    0.002    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:124(_parse_font_entry_darwin)
       21    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/sound_manager.py:98(play_ball_hit)
      117    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/game.py:434(_handle_mousebuttonup)
       95    0.000    0.000    0.000    0.000 {method 'set_volume' of 'pygame.mixer.Sound' objects}
      368    0.000    0.000    0.002    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:42(_simplename)
      368    0.000    0.000    0.000    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:48(_addfont)
       45    0.000    0.000    0.000    0.000 {method 'get_volume' of 'pygame.mixer.Sound' objects}
      116    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/game.py:421(_handle_mousebuttondown)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:305(resolve_shot)
       51    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:93(register_first_hit)
        5    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:117(_player_target_group)
        1    0.000    0.000    0.003    0.003 /Users/kirillp/billiard_game/src/sound_manager.py:21(__init__)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:204(_assign_groups_if_open)
        2    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:101(<dictcomp>)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:45(create_eightball_state)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:138(_summarize_shot)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/sound_manager.py:61(play_cue_hit)
        2    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/sound_manager.py:91(play_pocket)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:12(_rack_positions)
        5    0.000    0.000    0.001    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/pkgdata.py:45(getResource)
        3    0.000    0.000    0.000    0.000 {built-in method pygame.mouse.get_pos}
        4    0.000    0.000    0.006    0.001 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:390(SysFont)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:157(_first_contact_is_foul)
        4    0.000    0.000    0.004    0.001 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:342(initsysfonts)
        1    0.000    0.000    0.009    0.009 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/macosx.py:8(Video_AutoInit)
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.pre_init}
        1    0.000    0.000    0.004    0.004 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:183(initsysfonts_darwin)
        7    0.000    0.000    0.000    0.000 {method 'collidepoint' of 'pygame.rect.Rect' objects}
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/physics.py:283(reset_cue_ball)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:271(create_aliases)
        1    0.000    0.000    0.001    0.001 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/freetype.py:1(<module>)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:267(_turn_continues_after_shot)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:287(_apply_foul_and_turn_switch)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/game.py:341(_create_rail_segments)
        2    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:220(<genexpr>)
        1    0.000    0.000   24.594   24.594 /Users/kirillp/billiard_game/src/game.py:849(run)
        4    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/entities.py:31(center_x)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/physics.py:260(create_standard_pockets)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/entities.py:65(set_velocity)
        4    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:284(<genexpr>)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:127(_player_has_group_balls_left)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/entities.py:36(center_y)
        2    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:223(<genexpr>)
        2    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:364(<listcomp>)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/macosx.py:1(<module>)
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.set_reserved}
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:240(_handle_eight_ball_outcome)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:186(_handle_early_eight_ball)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/entities.py:148(<lambda>)



### Физика

         514409 function calls (514404 primitive calls) in 24.594 seconds

   Ordered by: internal time
   List reduced from 399 to 9 due to restriction <'physics'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
    13452    0.211    0.000    0.223    0.000 /Users/kirillp/billiard_game/src/physics.py:95(handle_segment_collisions)
      907    0.059    0.000    0.061    0.000 /Users/kirillp/billiard_game/src/physics.py:157(handle_ball_collisions)
    13452    0.036    0.000    0.042    0.000 /Users/kirillp/billiard_game/src/physics.py:275(is_ball_potted)
    13452    0.022    0.000    0.022    0.000 /Users/kirillp/billiard_game/src/physics.py:59(handle_wall_collision)
    13452    0.014    0.000    0.020    0.000 /Users/kirillp/billiard_game/src/physics.py:26(apply_friction)
    13452    0.010    0.000    0.010    0.000 /Users/kirillp/billiard_game/src/physics.py:12(update_position)
     1322    0.004    0.000    0.450    0.000 /Users/kirillp/billiard_game/src/game.py:500(_update_physics)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/physics.py:283(reset_cue_ball)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/physics.py:260(create_standard_pockets)



### Сущности

         514409 function calls (514404 primitive calls) in 24.594 seconds

   Ordered by: internal time
   List reduced from 399 to 4 due to restriction <'entities'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        4    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/entities.py:31(center_x)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/entities.py:65(set_velocity)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/entities.py:36(center_y)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/entities.py:148(<lambda>)



### Интерфейс

         514409 function calls (514404 primitive calls) in 24.594 seconds

   Ordered by: internal time
   List reduced from 399 to 81 due to restriction <'ui'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
     1377    3.029    0.002    3.029    0.002 {built-in method pygame.display.flip}
     1378    0.427    0.000    0.427    0.000 {built-in method pygame.event.get}
        1    0.384    0.384    0.384    0.384 {built-in method pygame.display.set_mode}
        1    0.208    0.208    0.219    0.219 {built-in method pygame.base.init}
       18    0.167    0.009    0.167    0.009 {built-in method pygame.image.load}
      418    0.139    0.000    0.139    0.000 {built-in method pygame.transform.rotate}
        1    0.102    0.102    0.102    0.102 {built-in method pygame.base.quit}
        1    0.101    0.101    0.101    0.101 {built-in method pygame.mixer.quit}
   266329    0.021    0.000    0.021    0.000 {built-in method math.hypot}
       18    0.017    0.001    0.017    0.001 {built-in method pygame.transform.smoothscale}
    18551    0.016    0.000    0.340    0.000 /Users/kirillp/billiard_game/src/ui.py:116(draw_object_ball)
        1    0.015    0.015    0.015    0.015 {built-in method pygame.mixer.init}
     4008    0.015    0.000    0.015    0.000 {built-in method pygame.draw.rect}
     1322    0.006    0.000    0.049    0.000 /Users/kirillp/billiard_game/src/ui.py:205(draw_info_button)
     1322    0.006    0.000    0.040    0.000 /Users/kirillp/billiard_game/src/ui.py:79(draw_ball)
     1322    0.005    0.000    1.535    0.001 /Users/kirillp/billiard_game/src/ui.py:19(draw_table)
      418    0.004    0.000    0.019    0.000 /Users/kirillp/billiard_game/src/ui.py:158(draw_power_indicator)
     2644    0.003    0.000    0.008    0.000 {built-in method builtins.sum}
      418    0.003    0.000    0.398    0.001 /Users/kirillp/billiard_game/src/ui.py:126(draw_cue)
     5611    0.002    0.000    0.002    0.000 {built-in method math.exp}
        1    0.001    0.001    0.001    0.001 {built-in method pygame.display.set_caption}
        2    0.001    0.001    0.001    0.001 {built-in method _posixsubprocess.fork_exec}
        1    0.001    0.001    0.001    0.001 {built-in method _imp.create_dynamic}
        2    0.001    0.000    0.001    0.000 {built-in method posix.read}
     1053    0.001    0.000    0.001    0.000 {built-in method builtins.len}
      421    0.000    0.000    0.000    0.000 {built-in method math.cos}
        4    0.000    0.000    0.000    0.000 {built-in method posix.listdir}
      205    0.000    0.000    0.000    0.000 {built-in method math.atan2}
       88    0.000    0.000    0.000    0.000 {built-in method builtins.min}
       22    0.000    0.000    0.000    0.000 {built-in method posix.stat}
      421    0.000    0.000    0.000    0.000 {built-in method math.sin}
        8    0.000    0.000    0.000    0.000 {built-in method io.open}
        3    0.000    0.000    0.000    0.000 {built-in method builtins.print}
     1148    0.000    0.000    0.000    0.000 {built-in method builtins.isinstance}
        2    0.000    0.000    0.000    0.000 {built-in method io.open_code}
        2    0.000    0.000    0.000    0.000 {built-in method marshal.loads}
     1041    0.000    0.000    0.000    0.000 {built-in method posix.fspath}
        2    0.000    0.000    0.000    0.000 {built-in method posix.open}
       56    0.000    0.000    0.000    0.000 {built-in method math.sqrt}
       93    0.000    0.000    0.000    0.000 {built-in method builtins.getattr}
       10    0.000    0.000    0.000    0.000 {built-in method builtins.next}
        3    0.000    0.000    0.000    0.000 {built-in method posix.lstat}
        8    0.000    0.000    0.000    0.000 {built-in method posix.close}
        1    0.000    0.000    0.000    0.000 {built-in method pyexpat.ParserCreate}
        3    0.000    0.000    0.000    0.000 {built-in method pygame.mouse.get_pos}
        4    0.000    0.000    0.000    0.000 {built-in method posix.pipe}
       37    0.000    0.000    0.000    0.000 {built-in method builtins.id}
        3    0.000    0.000    0.000    0.000 <frozen importlib._bootstrap>:87(acquire)
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.pre_init}
        2    0.000    0.000    0.000    0.000 {built-in method posix.uname}
        2    0.000    0.000    0.000    0.000 {built-in method posix.waitpid}
        5    0.000    0.000    0.000    0.000 {built-in method builtins.any}
       11    0.000    0.000    0.000    0.000 {built-in method builtins.hasattr}
       15    0.000    0.000    0.000    0.000 {built-in method _imp.acquire_lock}
        6    0.000    0.000    0.000    0.000 <frozen importlib._bootstrap_external>:79(_unpack_uint32)
        2    0.000    0.000    0.000    0.000 {built-in method posix.readlink}
        1    0.000    0.000    0.000    0.000 {built-in method _struct.calcsize}
        3    0.000    0.000    0.000    0.000 {built-in method builtins.setattr}
        4    0.000    0.000    0.000    0.000 {built-in method builtins.max}
        1    0.000    0.000    0.000    0.000 {built-in method sys.exit}
        2    0.000    0.000    0.001    0.000 {built-in method builtins.exec}
        2    0.000    0.000    0.000    0.000 {built-in method builtins.sorted}
        2    0.000    0.000    0.000    0.000 {built-in method _abc._abc_instancecheck}
        8    0.000    0.000    0.000    0.000 {built-in method _thread.allocate_lock}
        1    0.000    0.000    0.000    0.000 {built-in method _abc._abc_subclasscheck}
       15    0.000    0.000    0.000    0.000 {built-in method _imp.release_lock}
        7    0.000    0.000    0.000    0.000 {built-in method _thread.get_ident}
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.set_reserved}
        3    0.000    0.000    0.000    0.000 {built-in method _imp.is_frozen}
        6    0.000    0.000    0.000    0.000 {built-in method from_bytes}
        1    0.000    0.000    0.000    0.000 {built-in method _codecs.utf_8_decode}
        1    0.000    0.000    0.000    0.000 {built-in method _locale.nl_langinfo}
        2    0.000    0.000    0.000    0.000 {built-in method sys.exc_info}
        2    0.000    0.000    0.000    0.000 {built-in method posix.WIFSTOPPED}
        6    0.000    0.000    0.000    0.000 {built-in method _warnings._filters_mutated}
        2    0.000    0.000    0.000    0.000 {built-in method _imp._fix_co_filename}
        2    0.000    0.000    0.000    0.000 {built-in method sys.audit}
        3    0.000    0.000    0.000    0.000 {built-in method _stat.S_ISLNK}
        2    0.000    0.000    0.000    0.000 {built-in method posix.waitstatus_to_exitcode}
        1    0.000    0.000    0.000    0.000 {built-in method __new__ of type object at 0x104da6860}
        1    0.000    0.000    0.000    0.000 {built-in method _imp.exec_dynamic}



### Правила

         514409 function calls (514404 primitive calls) in 24.594 seconds

   Ordered by: internal time
   List reduced from 399 to 19 due to restriction <'rules'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
      907    0.002    0.000    0.002    0.000 /Users/kirillp/billiard_game/src/rules.py:80(all_balls_stopped)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:305(resolve_shot)
       51    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:93(register_first_hit)
        5    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:117(_player_target_group)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:204(_assign_groups_if_open)
        2    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:101(<dictcomp>)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:45(create_eightball_state)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:138(_summarize_shot)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:12(_rack_positions)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:157(_first_contact_is_foul)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:267(_turn_continues_after_shot)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:287(_apply_foul_and_turn_switch)
        2    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:220(<genexpr>)
        4    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:284(<genexpr>)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:127(_player_has_group_balls_left)
        2    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:223(<genexpr>)
        2    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:364(<listcomp>)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:240(_handle_eight_ball_outcome)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/rules.py:186(_handle_early_eight_ball)



### Звук

         514409 function calls (514404 primitive calls) in 24.594 seconds

   Ordered by: internal time
   List reduced from 399 to 6 due to restriction <'sound_manager'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.003    0.003    0.003    0.003 /Users/kirillp/billiard_game/src/sound_manager.py:38(load_sounds)
       21    0.000    0.000    0.001    0.000 /Users/kirillp/billiard_game/src/sound_manager.py:75(play_rail_hit)
       21    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/sound_manager.py:98(play_ball_hit)
        1    0.000    0.000    0.003    0.003 /Users/kirillp/billiard_game/src/sound_manager.py:21(__init__)
        3    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/sound_manager.py:61(play_cue_hit)
        2    0.000    0.000    0.000    0.000 /Users/kirillp/billiard_game/src/sound_manager.py:91(play_pocket)



### Библиотека PyGame

         514409 function calls (514404 primitive calls) in 24.594 seconds

   Ordered by: internal time
   List reduced from 399 to 40 due to restriction <'pygame'>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
     1377   16.957    0.012   16.957    0.012 {method 'tick' of 'pygame.time.Clock' objects}
     1377    3.029    0.002    3.029    0.002 {built-in method pygame.display.flip}
    27539    1.497    0.000    1.497    0.000 {method 'blit' of 'pygame.surface.Surface' objects}
     1377    0.758    0.001    0.758    0.001 {method 'fill' of 'pygame.surface.Surface' objects}
     1378    0.427    0.000    0.427    0.000 {built-in method pygame.event.get}
        1    0.384    0.384    0.384    0.384 {built-in method pygame.display.set_mode}
        1    0.208    0.208    0.219    0.219 {built-in method pygame.base.init}
       18    0.167    0.009    0.167    0.009 {built-in method pygame.image.load}
      418    0.139    0.000    0.139    0.000 {built-in method pygame.transform.rotate}
        1    0.102    0.102    0.102    0.102 {built-in method pygame.base.quit}
        1    0.101    0.101    0.101    0.101 {built-in method pygame.mixer.quit}
     5926    0.077    0.000    0.077    0.000 {method 'render' of 'pygame.font.Font' objects}
       18    0.017    0.001    0.017    0.001 {built-in method pygame.transform.smoothscale}
        1    0.015    0.015    0.015    0.015 {built-in method pygame.mixer.init}
     4008    0.015    0.000    0.015    0.000 {built-in method pygame.draw.rect}
       17    0.014    0.001    0.014    0.001 {method 'convert_alpha' of 'pygame.surface.Surface' objects}
    22251    0.012    0.000    0.012    0.000 {method 'get_rect' of 'pygame.surface.Surface' objects}
        1    0.001    0.001    0.001    0.001 {built-in method pygame.display.set_caption}
        4    0.001    0.000    0.002    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:366(font_constructor)
        1    0.001    0.001    0.001    0.001 {method 'convert' of 'pygame.surface.Surface' objects}
     5805    0.001    0.000    0.001    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:45(<genexpr>)
       47    0.000    0.000    0.000    0.000 {method 'play' of 'pygame.mixer.Channel' objects}
        1    0.000    0.000    0.004    0.004 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:152(_font_finder_darwin)
      368    0.000    0.000    0.002    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:124(_parse_font_entry_darwin)
       95    0.000    0.000    0.000    0.000 {method 'set_volume' of 'pygame.mixer.Sound' objects}
      368    0.000    0.000    0.002    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:42(_simplename)
      368    0.000    0.000    0.000    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:48(_addfont)
       45    0.000    0.000    0.000    0.000 {method 'get_volume' of 'pygame.mixer.Sound' objects}
        5    0.000    0.000    0.001    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/pkgdata.py:45(getResource)
        3    0.000    0.000    0.000    0.000 {built-in method pygame.mouse.get_pos}
        4    0.000    0.000    0.006    0.001 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:390(SysFont)
        4    0.000    0.000    0.004    0.001 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:342(initsysfonts)
        1    0.000    0.000    0.009    0.009 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/macosx.py:8(Video_AutoInit)
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.pre_init}
        1    0.000    0.000    0.004    0.004 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:183(initsysfonts_darwin)
        7    0.000    0.000    0.000    0.000 {method 'collidepoint' of 'pygame.rect.Rect' objects}
        1    0.000    0.000    0.000    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/sysfont.py:271(create_aliases)
        1    0.000    0.000    0.001    0.001 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/freetype.py:1(<module>)
        1    0.000    0.000    0.000    0.000 /Users/kirillp/Library/Python/3.9/lib/python/site-packages/pygame/macosx.py:1(<module>)
        1    0.000    0.000    0.000    0.000 {built-in method pygame.mixer.set_reserved}



