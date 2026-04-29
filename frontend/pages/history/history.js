// pages/history/history.js
const app = getApp();

Page({
  data: {
    currentTab: 0,
    historyList: [],
    trainList: []
  },

  onShow() {
    this.loadHistory();
  },

  switchTab(e) {
    const idx = e.currentTarget.dataset.idx;
    this.setData({ currentTab: idx });
    if (idx === 0) this.loadHistory();
    else this.loadTrainingHistory();
  },

  async loadHistory() {
    try {
      const res = await new Promise((resolve, reject) => {
        wx.request({
          url: `${app.globalData.apiBaseUrl}/visualization/predictions/recent?limit=50`,
          method: 'GET',
          success: (res) => resolve(res),
          fail: (err) => reject(err)
        });
      });
      if (res.data && res.data.success) {
        const list = res.data.data.map(item => ({
          ...item,
          confidencePercent: (item.confidence * 100).toFixed(1) + '%'
        }));
        this.setData({ historyList: list });
      }
    } catch (e) {
      console.error(e);
    }
  },

  async loadTrainingHistory() {
    try {
      const res = await new Promise((resolve, reject) => {
        wx.request({
          url: `${app.globalData.apiBaseUrl}/training/history?limit=20`,
          method: 'GET',
          success: (res) => resolve(res),
          fail: (err) => reject(err)
        });
      });
      if (res.data && res.data.success) {
        const list = res.data.data.map(item => ({
          ...item,
          accuracyPercent: item.final_accuracy ? (item.final_accuracy * 100).toFixed(1) + '%' : ''
        }));
        this.setData({ trainList: list });
      }
    } catch (e) {
      console.error(e);
    }
  }
});
