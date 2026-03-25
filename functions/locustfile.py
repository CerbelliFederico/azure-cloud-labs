import time
from locust import HttpUser, task, between

class WebsiteUser(HttpUser):

    @task
    def hello_world(self):
        self.client.get("/api/numericalintegralservice/0/3.14159")
