"""定义learning_logs的URL模式"""
#将URL映射到视图
from django.urls import path
#.号让python从当前urls.py模块所在的文件夹中导入views
from . import views
#app_name让Django能够将这个urls.py文件与项目内其他应用程序中的同名文件区分开来
app_name = 'learning_logs'
#列表：包含可在应用程序learning_logs中请求的网页
urlpatterns = [
    #主页
    #第一个实参:一个字符串,帮助Django正确的路由请求，空字符串与基础URL匹配（http://localhost:8000/）。其他的URL都与这个模式不匹配。如果请求的URL与任何既有的URL模式都不匹配，Django将返回一个错误页面。
    #第二个实参：指定了要调用view.py中的哪个函数
    #第三个实参：将这个URL模式的名称指定为index，让我们能够在其他项目文件中轻松引用它
    path('',views.index,name='index'),
    #显示所有主题的页面
    path('topics/',views.topics,name='topics'),
    #特定主题的详细页面
    path('topics/<int:topic_id>/',views.topic,name='topic'),
    #用于添加新主题的网页
    path('new_topic/',views.new_topic,name='new_topic'),
    #用于添加新条目页面
    path('new_entry/<int:topic_id>/',views.new_entry,name='new_entry'),
    #用于编辑条目的页面
    path('edit_entry/<int:entry_id>/',views.edit_entry,name='edit_entry'),

    
]