
from plyer import notification


def send_notification(title, message):

    try:

        notification.notify(
            title=title,
            message=message,
            app_name="SmartClean AI",
            timeout=10
        )

        print("\nDesktop notification sent successfully.")

    except Exception as error:

        print("\nUnable to send desktop notification.")
        print("Error:", error)


# Test notification
if __name__ == "__main__":

    send_notification(
        "SmartClean AI",
        "Your storage management agent is working!"
    )
