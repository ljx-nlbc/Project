from django.db import models
from django.contrib.auth.models import User

class Topic(models.Model):
    """用户学习的主题"""
    text = models.CharField(max_length=200)#CharField--由字符组成的数据，即文本,并将数据库设置成200个字符的预留空间。
    date_added = models.DateTimeField(auto_now_add=True)#记录日期和时间的数据。auto_noe_add=True，每当用户创建新主题的时候，Django都会将这个属性自动设置为当前的日期和时间。
    owner = models.ForeignKey(User,on_delete=models.CASCADE)

    def __str__(self):
        """返回模型的字符串表示"""
        return self.text

class Entry(models.Model):
    """学到有关某个主题的具体知识"""
    #ForeignKey-外键:数据库术语，指向数据库中的另一条记录，这里则是将每个条目关联到特定的主题
    #在创建每个主题时，都为其分配一个键(ID)。当需要在两项数据之间建立联系时，Django就会使用与每项信息相关联的键。
    #on_delete=models.CASCADE让Django在删除主题的同时删除所有与之相关联的条目，这称为级联删除
    topic = models.ForeignKey(Topic,on_delete=models.CASCADE)
    text = models.TextField()
    #按照创建顺序呈现条目，并在每个条目旁边放置时间戳
    date_added = models.DateTimeField(auto_now_add=True)
    #存储用于管理模型的额外信息。在这里，它让我们能够设置一个特殊属性，让Django在需要时使用Entries表示多个条目。如果没有这个类，Django将使用Entrys表示多个条目。
    class Meta:
        verbose_name_plural = 'entries'
    #__str__()方法告诉Django在呈现条目时应显示哪些信息。
    def __str__(self):
        if len(self.text) > 50:
            return f"{self.text[:50]}..."
        else:
            return f"{self.text[:50]}"