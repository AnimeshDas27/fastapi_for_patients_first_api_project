from typing import Annotated, Literal, Optional
from fastapi import FastAPI, Path , HTTPException ,Query
from pydantic import BaseModel, Field, computed_field
import json
from fastapi.responses import JSONResponse
app = FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description='id of the patient in the db', example='P001')]
    name: Annotated[str, Field(..., description='name of the patient', example='John Doe')]
    city: Annotated[str, Field(..., description='city of the patient', example='New York')]
    age:  Annotated[int, Field(..., gt=0,lt=120, description='age of the patient', example=30)]
    gender: Annotated[Literal['male','female', 'others'], Field(..., description='gender of the patient', example='Male')]
    height: Annotated[float, Field(..., gt=0, description='height of the patient in mtr', example=1.755)]
    weight: Annotated[float, Field(..., gt=0, description='weight of the patient in kg', example=70.5)]


@computed_field
@property
def bmi(self) -> float:
    bmi = round(self.weight / (self.height ** 2), 2)
    return bmi



@computed_field
@property
def vedict(self) -> str:
    
    if self.bmi < 18.5:
        return 'Underweight'
    elif self.bmi < 25:
        return 'Normal weight'
    elif  self.bmi < 30:
        return 'Overweight'
    else:
        return 'Obese'


def load_data():
    with open('patients.json', 'r') as f:    #f is for file object
                                             # r is for read mode
        data = json.load(f)

    return data
   
def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)
    

@app.get("/")

def hello():
 return {'message': 'Patient management system API'}   


@app.get('/about')
def about():
    return {'message': 'A fully functional patient management system API built using FastAPI allowing you to manage patient records'}



@app.get('/view')
def view():
    data = load_data()
    return data

@app.get('/patients/{patient_id}')
def view_patient(patient_id: str= Path(..., description='id of the patient in the db', example='P001')):   #loading all the patients
    data = load_data()


    if patient_id in data:
        return data[patient_id]
    else:
        raise HTTPException(status_code=404, detail={'error': 'Patient not found'})

@app.get('/sort')
def sort_patients(sort_by: str = Query(..., description='sort on basis of height, weight or bmi'),order: str = Query('asc', description='sort in asc or desc')):


        valid_fields = ['height', 'weight', 'bmi']
        if sort_by not in valid_fields:
            raise HTTPException(status_code=400, detail={ f'Invalid sort field. please choose from {valid_fields}'})

        elif order not in ['asc', 'desc']:
            raise HTTPException(status_code=400, detail={'Invalid order. please choose from asc or desc'})


class PatientUpdate(BaseModel):
          
        name: Annotated[Optional[str], Field(default=None)]
        city: Annotated[Optional[str], Field(default=None)]
        age: Annotated[Optional[int], Field(default=None, gt=0)]
        gender : Annotated[Optional[Literal['male','female', 'others']], Field(default=None)]
        height: Annotated[Optional[float], Field(default=None)]
        weight: Annotated[Optional[float], Field(default=None)] 

        @app.get('/sort')
        def sort_patients(sort_by: str, order: str ='asc'):
         data = load_data()

         sort_order = True if order == 'desc' else False
         sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

         return sorted_data
 
@app.post('/create')
def create_patient(patient: Patient):
    data = load_data()
    
    if patient.id in data:
        raise HTTPException(status_code=400, detail={'error': 'Patient with this id already exists'})

    data[patient.id ]= patient.model_dump(exclude=[id]) # Convert the Pydantic model to a dictionary

    save_data(data)
    return JSONResponse(status_code=201,content={'message':'patient created succesfully'}) 


@app.put('/edit/{patient_id}')
def update_patient(patient_id: str, patient_update: PatientUpdate):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail={'error': 'Patient not found'})

    existing_patient_info = data[patient_id]

    updated_patient_info = patient_update.model_dump(exclude_unset=True)
    for key, value in updated_patient_info.items():
            existing_patient_info[key] = value  

           # existing_patient_info -> pydantic object -> updated bmi+verdict-> pydantic object -> dict
            existing_patient_info['id'] = patient_id
            patient_pydantic_object = Patient(**existing_patient_info)

            existing_patient_info= patient_pydantic_object.model_dump(exclude='id')
            data[patient_id] = existing_patient_info

            save_data(data)

            return JSONResponse(status_code=200, content={'message': 'Patient data updated successfully'})
         # Update the patient data with the provided fields
