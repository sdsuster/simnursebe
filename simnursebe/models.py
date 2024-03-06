import datetime
from google.cloud.firestore import CollectionReference
from django.core.exceptions import ObjectDoesNotExist
from rest_framework.authentication import TokenAuthentication
from firebase_admin import auth
from rest_framework import exceptions


class BaseModel():
    id = None
    created = datetime.datetime.now()

    @staticmethod
    def from_dict(source, id, create_time):
        raise NotImplementedError

    def to_dict(self):
        raise NotImplementedError

    @staticmethod
    def collection() -> CollectionReference:
        raise NotImplementedError

    @classmethod
    def all(cls):
        return [cls.from_dict(doc.to_dict(), doc.id, doc.create_time) for doc in cls.collection().stream()]

    def save(self):
        doc = self.collection().document(document_id=self.id)
        doc.set(document_data=self.to_dict())
        self.id = doc.id
        return self

    @classmethod
    def get(cls, id):
        doc = cls.collection().document(id).get()
        if doc.exists:
            return cls.from_dict(doc.to_dict(), doc.id, doc.create_time)
        raise ObjectDoesNotExist

    @classmethod
    def toArrays(cls, docs):
        return [cls.from_dict(doc.to_dict(), doc.id, doc.create_time) for doc in docs]
    # @classmethod
    # def all(cls):
    #     return [cls.from_dict(doc.to_dict(), doc.id, doc.create_time) for doc in cls.collection().stream()]


class CustomTokenAuthentication(TokenAuthentication):
    def authenticate_credentials(self, key):

        try:
            decoded_token = auth.verify_id_token(key)
            uid = decoded_token['uid']
            user = auth.get_user(uid)
            return (user, key)
        except Exception:
            raise exceptions.AuthenticationFailed('Invalid token.')
