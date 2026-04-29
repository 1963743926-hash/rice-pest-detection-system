// custom-tab-bar/index.js
Component({
  data: {
    currentIndex: 0,
    tabList: [
      { pagePath: '/pages/index/index', text: '首页', icon: 'icon-zhuyuan' },
      { pagePath: '/pages/identify/identify', text: '识别', icon: 'icon-zhaopian' },
      { pagePath: '/pages/history/history', text: '历史', icon: 'icon-shijian' },
      { pagePath: '/pages/training/training', text: '训练', icon: 'icon-peizhi' },
      { pagePath: '/pages/statistics/statistics', text: '统计', icon: 'icon-tongji' }
    ]
  },

  methods: {
    switchTab(e) {
      const index = e.currentTarget.dataset.index;
      const url = this.data.tabList[index].pagePath;
      wx.switchTab({ url });
    }
  }
});
