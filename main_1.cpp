#include<iostream>
#include<vector>

using namespace std;

int calculateavailable(int totalcomputers,int occupiedcomputers){

    int available=totalcomputers-occupiedcomputers;

    return available;
}

int findhighest(vector<int>occupiedcomputers){
    int highest=occupiedcomputers[0];

    for(int i=1; i<occupiedcomputers.size(); i++){
        if(occupiedcomputers[i]>highest){
            highest=occupiedcomputers[i];
        }
    }
    return highest;
}

int findlowest(vector<int>occupiedcomputers){
    int lowest=occupiedcomputers[0];

    for(int i=1; i<occupiedcomputers.size(); i++){
        if(occupiedcomputers[i]<lowest){
            lowest=occupiedcomputers[i];
        }
    }

    return lowest;
}

int searchlab(int n, int labnumber){
    for(int i=0; i<n; i++){
        if(i+1==labnumber){
            return i;
        }
    }

    return -1;
}

int main(){

    cout<<"=========== CAMPUS RESOURCE ANALYZER ========== "<<endl;

    int n;

    cout<<"enter number of labs: ";
    cin>>n;

    vector<int>totalcomputers;
    vector<int>occupiedcomputers;

    cout<<"enter total computers: "<<endl;

    for(int i=0; i<n; i++){

        int value;

        cout<<" LAB "<<i+1<<" ";
        cin>>value;

        totalcomputers.push_back(value);
    }

    cout<<"enter occupied computers: "<<endl;

    for(int i=0; i<n; i++){
        int value;

        cout<<"LAB "<<i+1<<" :";
        cin>>value;

        occupiedcomputers.push_back(value);
    }

    cout<<endl<<" =============== INPUT SUMMARY =============== "<<endl;

    for(int i=0; i<n; i++){

        cout<<"LAB "<<i+1<<endl;
        cout<<"TOTAL COMPUTERS: "<<totalcomputers[i]<<endl;
        cout<<"OCCUPIED COMPUTERS: "<<occupiedcomputers[i]<<endl;
    }

    cout<<endl<<" ============== AVAILABLE COMPUTERS =============== "<<endl;
    for(int i=0; i<n; i++){

     int available=  calculateavailable(totalcomputers[i],occupiedcomputers[i]);

        cout<<"LAB "<<i+1<<endl;
        cout<<"available computers: "<<available<<endl;
    }

    cout<<"========== OCCUPANCY ANALYSIS ============= "<<endl;

    int highest=findhighest(occupiedcomputers);
    int lowest=findlowest(occupiedcomputers);

    cout<<"highest occupancy: "<<highest<<endl;
    cout<<"lowest occupancy: "<<lowest<<endl;

    for(int i=0; i<n; i++){
        if(occupiedcomputers[i]==highest){
            cout<<"highest occupancy lab: "<<i+1<<endl;
        }

        if(occupiedcomputers[i]==lowest){

            cout<<"lowest occupancy lab: "<<i+1<<endl;
        }
    }


cout<<endl<<"========== SEARCH LAB =========="<<endl;

int labnumber;

cout<<"Enter lab number to search: ";
cin>>labnumber;

int index = searchlab(n, labnumber);

if(index != -1){

    cout<<"Lab Found!"<<endl;

    cout<<"Total Computers: "<<totalcomputers[index]<<endl;

    cout<<"Occupied Computers: "<<occupiedcomputers[index]<<endl;

}
else{

    cout<<"Lab Not Found!"<<endl;

}


    return  0;
}