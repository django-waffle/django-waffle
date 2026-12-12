from django.db.models.signals import m2m_changed
from django.dispatch import receiver

from waffle import get_waffle_flag_model


@receiver(m2m_changed, sender=get_waffle_flag_model().users.through)
@receiver(m2m_changed, sender=get_waffle_flag_model().groups.through)
def flag_membership_changed(sender, instance, action, reverse, pk_set, **kwargs):
    flag_model = get_waffle_flag_model()

    # https://docs.djangoproject.com/en/dev/ref/signals/#m2m-changed
    if not reverse:
        if action in ('post_add', 'post_remove', 'post_clear'):
            instance.flush()
        return

    if action in ('post_add', 'post_remove'):
        flags = flag_model.objects.filter(pk__in=pk_set)
    elif action == 'pre_clear':
        # post_clear has no pk_set, so find the flags before their rows are deleted.
        field = 'users' if sender is flag_model.users.through else 'groups'
        flags = flag_model.objects.filter(**{field: instance})
    else:
        return

    for flag in flags:
        flag.flush()
