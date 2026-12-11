const area = document.getElementById('area');
const feverbutton = document.getElementById('feverbutton');
let builds = null;
let upgrads = null;
let money = 0;
let mps = 0;
let mpc = 1;
let fevermagn = 0;
let feverinterval = 0;
let nowfever = [{}];
let fevers = ["lucky","fever","buildfever","clickfever"];
let othermagn = [{name:"feversec",time:180},{name:"fevermaxinterval",time:240}];
const showbuilds = document.getElementById('showbuilds')
if(document.cookie){
    console.log("temp");
}
else{
    builds = [
        {name:"cursor",cost:15,owned:0,mpb:1,pow:1},
        {name:"laborer",cost:100,owned:0,mpb:15,pow:1},
        {name:"farm",cost:1000,owned:0,mpb:30,pow:1}
    ];
}
function updatemps(builds){
    mps = 0;
    builds.forEach((b,i) => {
        mps += (b.mpb * b.pow * b.owned);
    })
}
showbuilds.addEventListener('click',(e) => {
    if(e.target.tagName == "BUTTON"){
        const targetindex = e.target.dataset.index
        const t = builds[targetindex];
        const name = t['name']
        const cost = t['cost']
        if(money >= cost){
            money -= cost;
            builds[targetindex].owned += 1;
            builds[targetindex].cost = Math.ceil(builds[targetindex].cost *= 1.1);
            e.target.textContent = `${name} 価格:${builds[targetindex].cost}`;
            updatemps(builds);
            show();
        }
    }
});
function gb(builds){
    builds.forEach((b,i) => {
        g = document.createElement('button');
        g.textContent = `${b.name} 価格:${b.cost}`;
        g.className = b.name;
        g.dataset.index = i;
        showbuilds.appendChild(g);
    });
}
function show(){
    showmoney = document.getElementById('showmoney');
    showmps = document.getElementById('showmps');
    showmpc = document.getElementById('showmpc');
    showmoney.textContent = `所持金:${money}`;
    showmps.textContent = `mps:${mps}`;
    showmpc.textContent = `mpc:${mpc}`;
}
function clicked(mpc){
    money += mpc;
    show()
}
function increase(mps){
    money += mps;
}
function feverprocess(){
    if(feverinterval > 0){
        feverinterval -= 1;
        return;
    }
    else if(feverinterval == 0){
        feverbutton.style.display = 'block';
        feverbutton.style.left = Math.floor(Math.random() * (area.clientWidth - feverbutton.width));
        feverbutton.style.top = Math.floor(Math.random() * (area.clientHeight - feverbutton.height));
        feverinterval -= 1;
        return;
    }
    else if(feverinterval > -3){
        feverbutton.style.width += "10px";
        feverbutton.style.height += "10px";
        feverinterval -= 1;
        return;
    }
    else if(feverinterval <= -3 && feverinterval > -8){
        feverinterval -=1;
        return;
    }
    else if(feverinterval < -7 && feverinterval > -10){
        feverbutton.style.width -= 10;
        feverbutton.style.height -= 10;
        feverinterval -= 1;
        return;
    }
    else if(feverinterval < -9){
        feverinterval = Math.floor(Math.random() * othermagn.find(i => i.name == "fevermaxinterval").time) + 60;
        feverbutton.style.display = 'none';
        feverbutton.style.width = 100;
        feverbutton.style.height = 100;
        feverinterval -= 1;
        return;
    }
}
feverbutton.addEventListener("click", function (e) {
    let double = false;
    const feverkind = fevers.length;
    const choosefever = fevers[Math.round(Math.random() * feverkind)];
    if(choosefever = "lucky"){
        money += ((mps * fevermagn) * 60);
        alert("ラッキー！");
    }
    else if(choosefever = "fever"){
        nowfever.forEach(n => {
            if(n.name == "fever"){
                temp;
            }
        });
    }
});
setInterval(() => {
    increase(mps);
    show();
    feverprocess();
    console.log(feverinterval);
}, 1000);
gb(builds);
feverinterval = 5;