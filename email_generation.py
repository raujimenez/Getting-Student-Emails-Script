import getpass
import sys

import requests

#Created by Raul Jimenez, UTA CS Senior
"""
    Since some teachers do not allow us to mass email other students on canvas because they have the options disabled 
    I decided to create a script that would allow me approximatly get the list of all emails for the students in the course number

    If you guys want to extend the code please feel free, I just wanted to create it to create a groupme for CSE 3315

    NOTE: I do realize that this will not work if the student has a number after their name, this is to approximate.
    Hopefully someone will send them the link to the group me.

    for more information please visit the api for canvas
"""

BASE_URL = "https://uta.instructure.com/api/v1"
EMAIL_DOMAIN = "mavs.uta.edu"


def fetch_students(course_id, token):
    """Return every student in the course, following Canvas pagination (Link header)."""
    # /students is deprecated; /users with enrollment_type[] is the supported endpoint.
    url = BASE_URL + "/courses/" + course_id + "/users"
    params = {"enrollment_type[]": "student", "per_page": 100}
    headers = {"Authorization": "Bearer " + token}
    students = []
    while url:
        r = requests.get(url, headers=headers, params=params)
        r.raise_for_status()
        students.extend(r.json())
        # The "next" URL already carries the query string, so don't resend params.
        url = r.links.get("next", {}).get("url")
        params = None
    return students


def make_email(sortable_name):
    """Build an approximate email from a Canvas 'Last, First' sortable name."""
    if "," in sortable_name:
        last_name, first_name = sortable_name.split(",", 1)
    else:
        parts = sortable_name.split()
        if len(parts) < 2:
            return None
        first_name, last_name = parts[0], parts[-1]
    first_name = first_name.replace(" ", "").replace(",", "").lower()
    last_name = last_name.replace(" ", "").replace(",", "").lower()
    if not first_name or not last_name:
        return None
    return first_name + "." + last_name + "@" + EMAIL_DOMAIN


def main():
    course_id = input('Input the course id (can be found on URL bar when looking at course): ').strip()
    # For more information on how to generate a token please see https://community.canvaslms.com/docs/DOC-10806-4214724194
    token = getpass.getpass('Input the token (this can be generated in the settings tab in the canvas profile; input is hidden): ').strip()

    try:
        students = fetch_students(course_id, token)
    except requests.HTTPError as err:
        status = err.response.status_code if err.response is not None else "unknown"
        print("Canvas request failed (HTTP " + str(status) + "). Check that the token and course id are valid.")
        sys.exit(1)

    for student in students:
        email = make_email(student.get('sortable_name', ''))
        if email:
            print(email)
        else:
            print("# could not build an email for: " + student.get('name', '<unknown>'))


if __name__ == "__main__":
    main()
