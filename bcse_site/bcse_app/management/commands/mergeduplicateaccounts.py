from django.core.management.base import BaseCommand
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.sites.models import Site
from bcse_app import models, views
import pandas as pd
import tempfile
from pathlib import Path
import boto3
from django.template.loader import get_template
from django.core.mail import EmailMessage

class Command(BaseCommand):

    def handle(self, *args, **options):
        #merge user accounts as of 12/9/2026
        merge_ids = {
            15: 14,
            1473: 14,
            2030: 1958,
            1412: 1409,
            1189: 1115,
            1698: 1115,
            1876: 462,
            61: 1805,
            1874: 784,
            746: 1877,
            378: 391,
            1872: 1292,
            866: 1870,
            1177: 1380,
            22: 66,
            55: 98,
            1606: 1562,
            1844: 1963,
            182: 1655,
            184: 1985,
            210: 270,
            858: 1568,
            320: 294,
            275: 1888,
            1352: 1488,
            221: 198,
            234: 1710,
            1382: 344,
            299: 233,
            319: 365,
            309: 1385,
            289: 1221,
            390: 389,
            409: 1353,
            439: 1977,
            402: 428,
            437: 441,
            1901: 488,
            581: 2006,
            526: 560,
            559: 560,
            1705: 560,
            859: 482,
            576: 577,
            571: 1362,
            619: 1603,
            1588: 1552,
            1390: 2015,
            777: 739,
            778: 794,
            785: 414,
            773: 170,
            867: 1417,
            842: 852,
            841: 509,
            905: 959,
            947: 1509,
            1649: 1978,
            1392: 957,
            897: 1357,
            958: 876,
            863: 992,
            983: 1468,
            1882: 1694,
            1008: 1013,
            1014: 1013,
            1012: 1015,
            1449: 1680,
            1090: 1082,
            1079: 1077,
            1071: 1604,
            1060: 1618,
            1388: 1610,
            1904: 1204,
            1126: 1209,
            1196: 1152,
            1119: 1118,
            1226: 1495,
            1130: 1495,
            1238: 1704,
            1198: 1643,
            1257: 1261,
            1254: 1286,
            1278: 1277,
            1472: 1996,
            1973: 1819,
            1311: 1310,
            77: 107,
        }

        '''current_site = Site.objects.get_current()
        domain = current_site.domain
        subject = "BCSE Duplicate Accounts merged"
        if domain != 'bcse.northwestern.edu':
            subject = '***** TEST **** '+ subject + ' ***** TEST **** '

        transfer_log = []
        for old_id, new_id in merge_ids.items():
            try:
                old_user = models.UserProfile.objects.get(id=old_id)
                new_user = models.UserProfile.objects.get(id=new_id)
                print(f"Merging id {old_id} into id {new_id}")

                log = {'old_id': old_id, 'new_id': new_id,}

                #update workshop invitee
                wi_count = models.WorkshopInvitee.objects.filter(
                    user__id=old_id
                ).update(user=new_user)

                log['Workshop Invitee count'] =  wi_count

                #update teacher leaders
                tl_count = models.TeacherLeader.objects.filter(
                    teacher__id=old_id
                ).update(teacher=new_user)

                log['Teacher Leader count'] =  tl_count

                #update workshop registration
                reg_count = models.Registration.objects.filter(
                    user__id=old_id
                ).update(user=new_user)

                log['Workshop Registration count'] =  reg_count

                #update box reservation
                box_count = models.Reservation.objects.filter(
                    user__id=old_id
                ).update(user=new_user)

                log['Box Reservation count'] =  box_count

                # update box assignee
                box_assingee_count = models.Reservation.objects.filter(
                    assignee__id=old_id
                ).update(assignee=new_user)

                log['Box Reservation Assignee count'] =  box_assingee_count

                #update box pickup assignee
                box_pickup_assignee_count = models.Reservation.objects.filter(
                    pickup_assignee__id=old_id
                ).update(pickup_assignee=new_user)

                log['Box Reservation Pickup Assignee count'] =  box_pickup_assignee_count

                #update box created by
                box_created_count = models.Reservation.objects.filter(
                    created_by__id=old_id
                ).update(created_by=new_user)

                log['Box Reservation Created count'] =  box_created_count

                #update reservation message

                box_message_created_count = models.ReservationMessage.objects.filter(
                    created_by__id=old_id
                ).update(created_by=new_user)

                log['Box Reservation Message Created count'] =  box_message_created_count


                # Update viewed_by ManyToMany relationship
                box_messages = models.ReservationMessage.objects.filter(
                    viewed_by__id=old_id
                )

                viewed_count = box_messages.count()

                for message in box_messages:
                    message.viewed_by.add(new_id)
                    message.viewed_by.remove(old_id)

                log['Box Reservation Message Viewed count'] =  viewed_count

                #update Survey submission
                survey_submission_count = models.SurveySubmission.objects.filter(
                    user__id=old_id
                ).update(user=new_user)

                log['Survey submission count'] =  survey_submission_count

                #make primary email of old_id the secondary email of new_id if new_id does not already have a secondary email
                #and mask the emails of old_id
                if not new_user.secondary_email:
                    new_user.secondary_email = old_user.user.email

                if old_user.photo_release_complete and not new_user.photo_release_complete:
                    new_user.photo_release_complete = True

                #add admin notes of new account about the merge
                new_user.admin_notes = "\n".join(filter(None, [
                    new_user.admin_notes,
                    f"Merged from User ID {old_id}"
                ]))

                old_user.user.email = 'moved_'+old_user.user.email
                if old_user.secondary_email:
                    old_user.secondary_email = 'moved_'+old_user.secondary_email

                #inactivate the old user account
                old_user.user.is_active = False
                old_user.user.save()
                old_user.save()

                new_user.save(update_fields=['secondary_email', 'admin_notes', 'photo_release_complete'])



                #send an email to the user notifying about the duplicate account merge and ask them to reset their password

                email_body = f"Your account with email {old_user.user.email} has been merged with the account with email {new_user.user.email}.  All the data associated with the old accounts\
                    has been transferred over to the new account.  Please reset your password for the account with email {new_user.user.email} before logging in."

                context = {'email_body': email_body, 'domain': domain}
                body = get_template('bcse_app/EmailGeneralTemplate.html').render(context)

                email_addresses = [new_user.user.email]
                if new_user.secondary_email:
                    email_addresses.append(new_user.secondary_email)
                email = EmailMessage(subject, body, settings.DEFAULT_FROM_EMAIL, email_addresses)

                email.content_subtype = "html"
                result = email.send(fail_silently=True)

                log['Emailed User'] =  "Success" if result else "Failed"

                transfer_log.append(log)


            except models.UserProfile.DoesNotExist as e:
                print(f"One of the accounts {old_id} or {new_id} does not exist. Skipping merge")
                continue

        s3 = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION_NAME
        )
        bucket = settings.AWS_STORAGE_BUCKET_NAME

        with tempfile.TemporaryDirectory() as temp_dir:

            local_file = Path(temp_dir) / "DuplicateAccountTransferLog.xlsx"
            dest = "export/DuplicateAccountTransferLog.xlsx"

            # Create Excel
            df = pd.DataFrame(transfer_log)
            df.to_excel(local_file, index=False, engine="openpyxl")

            # Upload to S3
            s3.upload_file(
                str(local_file),
                bucket,
                dest
            )

            print(f"Uploaded successfully: s3://{bucket}{dest}")

        '''
        duplicate_reg_log = []
        for old_id, new_id in merge_ids.items():
            try:
                old_user = models.UserProfile.objects.get(id=old_id)
                new_user = models.UserProfile.objects.get(id=new_id)

                old_reg = models.Registration.objects.filter(user__id=old_id)
                new_reg = models.Registration.objects.filter(user__id=new_id)

                old_reg_workshop_id = set(old_reg.values_list('workshop_registration_setting__workshop__id', flat=True))
                new_reg_workshop_id = set(new_reg.values_list('workshop_registration_setting__workshop__id', flat=True))

                overlap_workshop_ids = old_reg_workshop_id & new_reg_workshop_id

                if overlap_workshop_ids:

                    overlap_workshop_ids_str = ','.join(map(str, overlap_workshop_ids))

                    log = {'old_id': old_id, 'new_id': new_id,}

                    log['duplicate_reg'] = {}
                    for overlap_id in overlap_workshop_ids:
                        log['duplicate_reg'][overlap_id] = [
                            old_reg.filter(workshop_registration_setting__workshop__id=overlap_id)[0].status,
                            new_reg.filter(workshop_registration_setting__workshop__id=overlap_id)[0].status
                        ]

                    duplicate_reg_log.append(log)

            except models.UserProfile.DoesNotExist as e:
                print(f"One of the accounts {old_id} or {new_id} does not exist. Skipping merge")
                continue

        print(duplicate_reg_log)


