from simulations.serializers import SimulationSerializer, ChatSerializer, MemberSerializer
from rest_framework.response import Response
from rest_framework.views import APIView
from simulations.models import Simulation
from rest_framework.status import HTTP_201_CREATED, HTTP_400_BAD_REQUEST, HTTP_404_NOT_FOUND
from main_utils.chatgpt import ChatGPT
from django.core.exceptions import ObjectDoesNotExist
from simulations.models import Chat, ChatPersistent, Member
from firebase_admin import auth

# Create your views here.


class SimulationsList(APIView):

    def get_object(self, pk, current_user_id):
        try:
            sim = Simulation.objects.get(id=pk)
            members = sim.member_set.all()

            sim.members = auth.get_users(
                [auth.UidIdentifier(x.uid) for x in members]).users

            for member in sim.members:
                if current_user_id == member.uid:
                    member.current_user = True
                    print(member.uid)
                    break
            return Response(SimulationSerializer(sim).data)
        except ObjectDoesNotExist:
            return Response(status=HTTP_404_NOT_FOUND)

    def get(self, request, pk=None, format=None):
        if pk is not None:
            return self.get_object(pk, current_user_id=request.user.uid)
        simuations = Simulation.objects.filter(member__uid=request.user.uid)
        serializer = SimulationSerializer(simuations, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = SimulationSerializer(data=request.data)
        if serializer.is_valid():
            msg = ChatGPT().run(serializer.validated_data['title'])
            chats = Chat()
            sim = serializer.create(serializer.validated_data)
            sim.content = msg.content
            sim.chat_id = chats.id

            sim.save()
            member = Member(uid=request.user.uid,
                            email=request.user.email, simulation=sim, owner=True)
            member.save()
            chats.id = str(sim.id)
            chats.save()

            return Response(SimulationSerializer(sim).data, status=HTTP_201_CREATED)
        return Response(serializer.errors, status=HTTP_400_BAD_REQUEST)


class MemberList(APIView):
    def post(self, request, pk):
        serializer = MemberSerializer(data=request.data)
        if serializer.is_valid():
            try:
                if (Member.objects.filter(
                        email=serializer.validated_data['email'], simulation=pk).exists()):

                    return Response({'email': ['User already added']}, status=HTTP_400_BAD_REQUEST)
                user = auth.get_user_by_email(
                    serializer.validated_data['email'])

                member = Member()
                member.email = user.email
                member.uid = user.uid
                member.simulation_id = pk
                member.save()
                return Response(MemberSerializer(user).data, status=HTTP_201_CREATED)
            except auth.UserNotFoundError:
                return Response({'email': ['User doesnot exists']}, status=HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=HTTP_400_BAD_REQUEST)


class ChatList(APIView):
    def get(self,  request, pk, format=None):

        # chats = Chat.collection().where(
        #     filter=firestore.FieldFilter("simulation_id", "==", pk)).get()
        chats = ChatPersistent.objects.filter(simulation=pk)

        serializer = ChatSerializer(chats, many=True)
        return Response(serializer.data)

    def post(self, request, pk):
        serializer = ChatSerializer(data=request.data)
        if serializer.is_valid():
            chat_persistent = serializer.save(
                sender=request.user.uid, simulation_id=pk)
            chat = Chat()
            chat.id = str(pk)
            chat.chat_id = str(chat_persistent.id)
            chat.content = serializer.validated_data['content']
            chat.sender = request.user.uid
            chat.simulation_id = pk
            chat.save()

            return Response(ChatSerializer(chat_persistent).data, status=HTTP_201_CREATED)
        return Response(serializer.errors, status=HTTP_400_BAD_REQUEST)
