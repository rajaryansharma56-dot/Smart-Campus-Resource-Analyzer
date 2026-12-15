
#include<iostream>
#include<vector>

using namespace std;

int countsuccessfulrequests(const vector<int>& statuscodes){
    int count=0;

    for(int i=0; i<statuscodes.size(); i++){
        if(statuscodes[i]>=200 && statuscodes[i]<=299){
            count++;
        }
    }
    return count;
}

int findhighest(vector<int>arr){
    int highest=arr[0];

    for(int i=1; i<arr.size(); i++){
        if(arr[i]>highest){
            highest=arr[i];
        }
    }

    return highest;
}

int findlowest(vector<int>arr){
    int lowest=arr[0];

    for(int i=1; i<arr.size(); i++){
        if(arr[i]<lowest){
            lowest=arr[i];
        }
    }
    return lowest;
}

int binary_search(vector<int>arr,int tar){
    int st=0;
    int end=arr.size()-1;

    while(st<=end){
        int mid=st+(end-st)/2;

        if(tar>arr[mid]){
            st=mid+1;
        }
        else if(tar<arr[mid]){
            end=mid-1;
        }
        else{
            return mid;
        }
    }

    return -1;
}

int secondhighest(vector<int>arr){
    int highest=arr[0];
    int second=-1;

    for(int i=1; i<arr.size(); i++){

        if(arr[i]>highest){
            second=highest;
            highest=arr[i];
        }
        else if(arr[i]>second && arr[i]!=highest){
            second=arr[i];
        }
    }

    return second;
}

double calculateaverage(const vector<int>& responsetimes){
    long long sum=0;

    for(int i=0; i<responsetimes.size(); i++){
        sum=sum+responsetimes[i];
    }

    double average=(double)sum/responsetimes.size();

    return average;
}

int countslowrequests(const vector<int>& responsetimes){
    int count=0;

    for(int i=0; i<responsetimes.size(); i++){
        if(responsetimes[i]>500){
            count++;
        }
    }
    return count;
}

int main(){

    cout<<"=========== NETWORK RESPONSE TIME ANALYZER ==========="<<endl;

    int n;

    cout<<"Enter total number of network requests: "<<endl;
    cin>>n;

    if(n<=0){
        cout<<"Invalid number of requests!"<<endl;
        return 0;
    }
    else{
        cout<<"Number of requests accepted: "<<endl;
    }

    vector<int>responsetimes;

    for(int i=0; i<n; i++){

        int time;

        cout<<"Enter response time in milliseconds: "<<endl;
        cin>>time;

        if(time>=0){
            responsetimes.push_back(time);
        }
        else{
            cout<<"Invalid response time!"<<endl;
            i--;
        }
    }

    cout<<"Stored response times: "<<endl;

    for(int i=0; i<responsetimes.size(); i++){
        cout<<responsetimes[i]<<" ";
    }

    cout<<endl;

    int result=findhighest(responsetimes);
    cout<<"Highest response time: "<<result<<" ms"<<endl;

    int result2=findlowest(responsetimes);
    cout<<"Lowest response time: "<<result2<<" ms"<<endl;

    double result3=calculateaverage(responsetimes);
    cout<<"Average response time: "<<result3<<" ms"<<endl;

    int result4=countslowrequests(responsetimes);
    cout<<"Slow requests: "<<result4<<endl;

    return 0;
}
