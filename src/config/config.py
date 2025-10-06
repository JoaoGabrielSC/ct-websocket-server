from enum import StrEnum


class Action(StrEnum):
    CREATE = "CREATE"
    ENTER = "ENTER"
    MESSAGE = "MESSAGE"
    SEND_DATA = "SEND_DATA"
    GET_DATASET = "GET_DATASET"


class Status(StrEnum):
    CREATE_OK = "CREATE_OK"
    ENTER_OK = "ENTER_OK"
    ENTER_ERROR = "ENTER_ERROR"
    MESSAGE = "MESSAGE"
    FILE_COUNT = "FILE_COUNT"
    NO_DATA = "NO_DATA"
    ERROR = "ERROR"
    LOAD = "LOAD"


class Message(StrEnum):
    ACTION = "action"
    ROOM = "room"
    DATA = "data"
    PATIENT_ID = "patient_id"
