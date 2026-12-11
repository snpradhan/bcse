from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tqdm import tqdm
from django.contrib.sites.models import Site

class Command(BaseCommand):

    def handle(self, *args, **options):
        current_site = Site.objects.get_current()
        domain = current_site.domain
        if domain == 'bcse.northwestern.edu':
            print("Mask email script cannot be run in production.")
            print("Exiting")
            return
        else:
            print(f"Mask email script is going to run on {domain}.  This will mask all primary and secondary email addresses of non-admin users on their user profile.")
            confirm = input("Enter 'C' to confirm or 'X' to exit: ")
            if confirm != 'C':
                print("Exiting")
                return

        users = User.objects.all().exclude(userProfile__user_role__in=['A', 'S'])
        for user in tqdm(users, desc="Masking emails"):

            if hasattr(user, 'userProfile'):
                tqdm.write(f"Processing id:{user.id}")

                user.email = 'user%s@email.com'% user.userProfile.id
                user.username = 'user%s@email.com'% user.userProfile.id
                user.set_password('user%s@email.com'% user.userProfile.id)
                user.save()

                if user.userProfile.secondary_email:
                    user.userProfile.secondary_email = 'user%s@secondaryemail.com'% user.userProfile.id
                    user.userProfile.save()
            else:
                tqdm.write(f"Deleting id:{user.id}")
                user.delete()
