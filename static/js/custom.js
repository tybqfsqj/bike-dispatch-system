
layui.use(['layer','element'], function(){
  var layer = layui.layer;
  var element = layui.element;
  // auto close alert messages
  setTimeout(function(){
    document.querySelectorAll('.layui-alert').forEach(function(el){ el.style.display='none'; });
  }, 4000);
});

// 侧边栏展开状态持久化：跨页面保持菜单展开
document.addEventListener('DOMContentLoaded', function(){
  var side = document.querySelector('.layui-side .layui-nav');
  if(!side) return;

  var STORAGE_KEY = 'nav_open_items';

  function getOpenSet() {
    try { return JSON.parse(sessionStorage.getItem(STORAGE_KEY) || '[]'); } catch(e) { return []; }
  }

  function saveOpenSet(arr) {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(arr));
  }

  function getItemKey(li) {
    var a = li.querySelector(':scope > a');
    return a ? a.textContent.trim() : null;
  }

  // 恢复上次展开状态
  var openSet = getOpenSet();
  if(openSet.length === 0) {
    // 首次加载：根据当前 URL 自动展开匹配的父菜单
    side.querySelectorAll('.layui-nav-item').forEach(function(li){
      var child = li.querySelector('.layui-nav-child');
      if(!child) return;
      var active = child.querySelector('a[href="' + location.pathname + '"]');
      if(active) {
        var key = getItemKey(li);
        if(key) openSet.push(key);
      }
    });
  }

  side.querySelectorAll('.layui-nav-item').forEach(function(li){
    var child = li.querySelector('.layui-nav-child');
    if(!child) return;
    var key = getItemKey(li);
    if(key && openSet.indexOf(key) !== -1) {
      li.classList.add('layui-nav-itemed');
      child.style.display = 'block';
    }
  });

  // 监听父菜单点击，更新 sessionStorage
  side.addEventListener('click', function(e){
    var link = e.target.closest('.layui-nav-item > a');
    if(!link) return;
    var item = link.parentElement;
    if(!item.querySelector('.layui-nav-child')) return;

    var key = getItemKey(item);
    if(!key) return;

    // 在 Layui 处理前判断当前状态
    var isOpen = item.classList.contains('layui-nav-itemed');
    var arr = getOpenSet();
    if(isOpen) {
      arr = arr.filter(function(k){ return k !== key; });
    } else {
      if(arr.indexOf(key) === -1) arr.push(key);
    }
    saveOpenSet(arr);
  }, true);

  // 点击子项时保存当前所有展开项（防止 Layui 收起后状态丢失）
  side.addEventListener('click', function(e){
    var dd = e.target.closest('.layui-nav-child dd a');
    if(!dd) return;
    var arr = [];
    side.querySelectorAll('.layui-nav-item').forEach(function(li){
      if(li.classList.contains('layui-nav-itemed')){
        var key = getItemKey(li);
        if(key) arr.push(key);
      }
    });
    saveOpenSet(arr);
  }, true);
});
