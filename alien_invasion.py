import sys
from time import sleep

import pygame

from setting import Settings
from game_stats import GameStats
from scoreboard import Scroeboard
from button import Button
from ship import Ship
from alien import Alien
from bullet import Bullet

class AlienInvasion:
    """管理游戏资源和行为的类"""
    def __init__(self):
        """初始化游戏并创建游戏资源"""
        pygame.init()
        self.clock = pygame.time.Clock()#定义一个时钟
        #初始化设置
        self.settings = Settings()
        #设置界面的长宽
        #self.screen = pygame.display.set_mode((0,0),pygame.FULLSCREEN)#将界面全屏化
        self.screen = pygame.display.set_mode((self.settings.screen_width,
                                                   self.settings.screen_height))
        #self.settings.screen_width = self.screen.get_rect().width
        #self.settings.screen_height = self.screen.get_rect().height
        
        pygame.display.set_caption("Alien Invasion")
        self.stats = GameStats(self)#创建一个用于存储游戏统计信息的实例
        self.sb = Scroeboard(self)
        self.ship = Ship(self)#创建飞船
        self.bullets = pygame.sprite.Group()#创建一个用于存储子弹的编组
        self.aliens = pygame.sprite.Group()#创建游戏人物
        self._create_fleet()
        #启动游戏后处于活动状态
        self.game_active = False

        #创建play按钮
        self.play_button = Button(self,"Play")

    def run_game(self):
        """开始游戏的主循环"""
        while True:
            self._check_events()
            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
            self._update_screen()                   
            self.clock.tick(60)#游戏帧率，确保循环每秒恰好运行60次

    def _check_events(self):
        #监听键盘和鼠标事件
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    self._check_keydown_events(event)
                elif event.type == pygame.KEYUP:
                    self._check_keyup_events(event)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    self._check_play_button(mouse_pos)

    def _check_play_button(self,mouse_pos):
        """在玩家单击play按钮时开始新游戏"""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            #还原游戏设置
            self.settings.initialize_dynamic_settings()
            #重置游戏的统计信息
            self.stats.reset_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()
            self.game_active = True

            #清空外星人列表和子弹列表
            self.bullets.empty()
            self.aliens.empty()

            #创建一个新的外星舰队，并将飞船放在屏幕底部的中央
            self._create_fleet()
            self.ship.center_ship()

            #隐藏光标
            pygame.mouse.set_visible(False)
                         
    def _check_keydown_events(self,event):
        """响应按下"""
        if event.key == pygame.K_RIGHT:
            #向右移动飞船
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            #向左移动飞船
            self.ship.moving_left = True
        elif event.key == pygame.K_UP:
            #向上移动飞船
            self.ship.moving_up = True
        elif event.key == pygame.K_DOWN:
            #向下移动飞船
            self.ship.moving_down = True
        elif event.key == pygame.K_q:
            #self.screen = pygame.display.set_mode((self.settings.screen_width,
            #                                       self.settings.screen_height))
            #self._update_screen()
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
        
    def _check_keyup_events(self,event):
        """响应释放"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        if event.key == pygame.K_LEFT:
            self.ship.moving_left = False
        if event.key == pygame.K_UP:
            self.ship.moving_up = False
        if event.key == pygame.K_DOWN:
            self.ship.moving_down = False

    def _check_fleet_edges(self):
        """在有外星人到达边缘时采取相应的措施"""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break
    
    def _change_fleet_direction(self):
        """将整个外形舰队向下移动，并改变它们的方向"""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _check_bullet_alien_collisions(self):
        """响应子弹和外星人的碰撞"""
        #检查是否有子弹击中了外星人
        #如果是，就删除相应的子弹和外星人
        collisions = pygame.sprite.groupcollide(self.bullets,self.aliens,True,True)
        if collisions:
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()
        if not self.aliens:
            """删除现有的子弹并创建一个新的外星舰队"""
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()

            #提高等级
            self.stats.level += 1
            self.sb.prep_level()

    def _check_aliens_botton(self):
        """检查是否有外星人到达了屏幕的下边缘"""
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                #像飞船被撞到一样进行处理
                self._ship_hit()
                break

    def _fire_bullet(self):
        """创建一颗子弹,并将其加入编组bullets"""
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _create_fleet(self):
        """创建一个外星舰队"""
        #创建一个外星人，再不断添加，直到没有空间再添加外星人为止
        #外星人的间距为外星人的宽度和外星人的高度
        alien = Alien(self)
        alien_width,alien_hight = alien.rect.size

        current_x,current_y = alien_width,alien_hight
        while current_y < (self.settings.screen_height - 3 * alien_hight):
            while current_x < (self.settings.screen_width-2*alien_width):
                self._create_alien(current_x,current_y)
                current_x += 2 * alien_width

            #添加一行外星人后，重置x值并递增y的值
            current_x = alien_width
            current_y += 2 * alien_hight

    def _create_alien(self,x_position,y_position):
        """创建一个外星人并将其放在当前行中"""
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)

    def _update_screen(self):
        """更新屏幕上的图像，并切换到新屏幕"""
        #每次循环时都重绘屏幕
        self.screen.fill(self.settings.bg_color)#调用fill()方法用这种背景色填充屏幕。fill()方法用于处理surface，只接受一个表示颜色的实参
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()
        self.aliens.draw(self.screen)

        #显示得分
        self.sb.show_score()

        #如果游戏处于非活动状态，就绘制Play按钮
        if not self.game_active:
            self.play_button.draw_button()

        #让最近绘制的屏幕可见
        pygame.display.flip()

    def _update_bullets(self):
        """更新子弹位置并删除已经消失的子弹"""
        #更新子弹的位置
        self.bullets.update()
        #删除已经消失的子弹
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
        self._check_bullet_alien_collisions()
        
    def _update_aliens(self):
        """检查是否有外星人位于屏幕边缘，更新外星舰队中所有外星人的位置"""
        self._check_fleet_edges()
        self.aliens.update()

        #检测外星人和飞船之间的碰撞
        #spritecollideany() 函数接受两个实参：一个精灵和一个编组。
        #它检查编组是否有成员与精灵发生了碰撞，并在找到与精灵发生碰撞
        #的成员后停止遍历编组。这里它遍历aliens编组
        if pygame.sprite.spritecollideany(self.ship,self.aliens):
            self._ship_hit()

        #检查是否有外星人到达了屏幕的下边缘
        self._check_aliens_botton()

    def _ship_hit(self):
        """响应飞船和外星人的碰撞"""
        #将ships_left减1
        if self.stats.ships_left > 0:
            self.stats.ships_left -= 1
            self.sb.prep_ships()

            #清空外星人列表和子弹列表
            self.bullets.empty()
            self.aliens.empty()

            #创建一个新的外星舰队，并将飞船放在屏幕底部的中央
            self._create_fleet()
            self.ship.center_ship()

            #暂停
            sleep(0.5)
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)

if __name__ == '__main__':
    #创建游戏实力并运行游戏
    ai = AlienInvasion()
    ai.run_game()